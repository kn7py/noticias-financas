"""Gera o HTML final da página única."""
from __future__ import annotations

from datetime import datetime, timedelta

from appjs import JS
from calendario import bloco_eventos
from carteira import CARTEIRA_HTML, CARTEIRA_JS
from config import FEEDS, LISBOA, MESES, MESES_LONGOS, TEMAS
from dividendos import planilha_html
from estilos import CSS, FAVICON
from extras import empresas_filtros_html, portfolio_page_html, regiao_extras_html
from glossario import dados_html, glossario_html, marcar, sheet_html
from impacto import badges_html, e_portfolio, empresas_atributo, empresas_html, ma_atributo, porque_html
from movimentos import bloco_movimentos
from semana import bloco_fim_de_semana, temas_html
from simulador import SIM_JS, simulador_page_html
from tom import tom_badge_html
from setores import SETORES
from util import data_longa, esc, iso_local, url_imagem_leve


def _quando(dt: datetime, agora: datetime) -> str:
    local = dt.astimezone(LISBOA)
    dif = max(0.0, (agora - dt).total_seconds())
    if dif < 60:
        return "agora"
    if dif < 3600:
        return f"há {int(dif // 60)} min"
    if dif < 86400:
        return f"há {int(dif // 3600)} h"
    hoje = agora.astimezone(LISBOA).date()
    dia = local.date()
    if dia == hoje - timedelta(days=1):
        return f"Ontem, {local:%H:%M}"
    return f"{local.day} {MESES[local.month - 1]}, {local:%H:%M}"


def _num_pt(valor: float, casas: int = 2) -> str:
    return f"{valor:,.{casas}f}".replace(",", "\u00a0").replace(".", ",")


def _bloco_fecho(fecho: list[dict] | None) -> str:
    if not fecho:
        return ""
    indices = []
    for item in fecho:
        variacao = item["variacao"]
        classe = "sobe" if variacao >= 0 else "desce"
        sinal = "+" if variacao >= 0 else "−"
        indices.append(
            '<div class="indice">'
            f'<span>{esc(item["nome"])}</span>'
            f'<strong>{_num_pt(item["valor"])}</strong>'
            f'<em class="{classe}">{sinal}{_num_pt(abs(variacao))}%</em>'
            '</div>'
        )
    dia = fecho[0]["data"].astimezone(LISBOA)
    rotulo_dia = f"{dia.day} de {MESES_LONGOS[dia.month - 1]}"
    return (
        '<section class="fecho" aria-label="Fecho de Wall Street">'
        f'<h2>Fecho de Wall Street <small>{esc(rotulo_dia)}</small></h2>'
        '<div class="indices">' + "".join(indices) + '</div>'
        '</section>'
    )


def _cartao(n: dict, agora: datetime, destaque: bool = False) -> str:
    resumo = f'<p class="resumo">{marcar(n["resumo"])}</p>' if n["resumo"] else ""
    tom_badge = tom_badge_html(n) if e_portfolio(n) else ""
    porque = porque_html(n) if destaque else ""
    setores = n.get("setores") or []
    etiquetas = "".join(f'<span class="setor">{esc(s)}</span>' for s in setores)
    regiao = "eua" if n.get("eua") else "mundo"
    foto = ""
    if n.get("imagem"):
        foto = (
            '<figure class="foto">'
            f'<img src="{esc(url_imagem_leve(n["imagem"]))}" data-orig="{esc(n["imagem"])}" '
            f'alt="{esc(n["titulo"])}" width="680" height="383" loading="lazy" decoding="async" '
            'referrerpolicy="no-referrer" '
            "onerror=\"if(!this.dataset.f){this.dataset.f='1';this.src=this.dataset.orig}else{var f=this.closest('figure');if(f)f.remove()}\">"
            '</figure>'
        )
    outras = ""
    if n.get("outras"):
        outras = (
            '<p class="outras">Também em: '
            + ", ".join(
                f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{esc(fonte)}</a>'
                for fonte, link in n["outras"]
            )
            + '</p>'
        )
    port = ' data-portfolio="1"' if e_portfolio(n) else ""
    return (
        f'<article class="noticia" data-regiao="{regiao}" data-setores="{esc("|".join(setores))}"'
        f' data-empresas="{esc(empresas_atributo(n))}"{port}{ma_atributo(n)}>'
        f'<h3><a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">{esc(n["titulo"])}</a></h3>'
        f'{porque}'
        f'{foto}'
        f'{resumo}'
        '<p class="meta">'
        f'<span class="fonte">{esc(n["fonte"])}</span>'
        '<span class="sep">·</span>'
        f'<time datetime="{iso_local(n["data"])}">{esc(_quando(n["data"], agora))}</time>'
        f'{etiquetas}'
        f'{badges_html(n)}{tom_badge}{empresas_html(n)}'
        '<span class="lida-tag">Lida</span>'
        '<button class="guardar" type="button" aria-pressed="false" aria-label="Guardar para ler depois">☆ Guardar</button>'
        '</p>'
        f'{outras}'
        '</article>'
    )


def _escolher_destaques(por_tema: dict[str, list[dict]], quantos: int = 3):
    itens = [(t, x) for t, _ in TEMAS for x in por_tema.get(t, []) if x.get("eua")]
    if not itens:
        itens = [(t, x) for t, _ in TEMAS for x in por_tema.get(t, [])]
    itens.sort(key=lambda tx: (
        0 if tx[1]["fonte"] == "AS Club" else 1,
        0 if tx[1].get("imagem") else 1,
        -tx[1]["data"].timestamp(),
    ))
    escolhidos: list[tuple[str, dict]] = []
    usados: set[int] = set()
    temas: set[str] = set()
    for t, x in itens:
        if len(escolhidos) >= quantos:
            break
        if t in temas:
            continue
        escolhidos.append((t, x))
        temas.add(t)
        usados.add(id(x))
    for t, x in itens:
        if len(escolhidos) >= quantos:
            break
        if id(x) not in usados:
            escolhidos.append((t, x))
            usados.add(id(x))
    return escolhidos


def _bloco_resumo(destaques: list[tuple[str, dict]], por_tema: dict[str, list[dict]]) -> str:
    linhas = []
    for t, rotulo in TEMAS:
        n = next((x for tt, x in destaques if tt == t), None)
        if n is None:
            lista = por_tema.get(t) or []
            n = lista[0] if lista else None
        if n is None:
            continue
        titulo = n["titulo"]
        if len(titulo) > 110:
            titulo = titulo[:110].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"
        linhas.append(
            f'<li><strong>{esc(rotulo)}</strong> '
            f'<a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">{esc(titulo)}</a></li>'
        )
    if not linhas:
        return ""
    return (
        '<section class="resumo-dia" aria-label="Resumo do dia">'
        '<h2>Resumo do dia</h2><ul>' + "".join(linhas) + '</ul></section>'
    )


def gerar_html(por_tema: dict[str, list[dict]], agora: datetime, total: int, falhas: int, fecho: list[dict] | None = None, extras: dict | None = None) -> str:
    extras = extras or {}
    listas = {t: list(por_tema.get(t) or []) for t, _ in TEMAS}
    destaques = _escolher_destaques(listas)
    for t, x in destaques:
        listas[t] = [y for y in listas[t] if y is not x]
    resumo_dia = _bloco_resumo(destaques, listas)
    eventos = extras.get("eventos") or []
    temas = extras.get("temas") or []
    topo_extra = (
        bloco_eventos(eventos, agora)
        + bloco_fim_de_semana(agora, temas, extras.get("fecho_semanal") or [], eventos)
        + temas_html(temas)
    )
    filtro_empresas = empresas_filtros_html(listas, destaques)
    todos_itens = [x for _, x in destaques] + [n for l in listas.values() for n in l]
    mov_fortes = bloco_movimentos(extras.get("portfolio") or [], todos_itens)
    dividendos = planilha_html(extras.get("logos") or {})
    vista_portfolio = portfolio_page_html(
        extras.get("portfolio") or [], todos_itens, extras.get("logos") or {}, agora
    )
    vista_simulador = simulador_page_html(extras.get("logos") or {})
    vista_carteira = CARTEIRA_HTML

    nav = "".join(
        f'<a href="#{t}">{rotulo}</a>' for t, rotulo in TEMAS if listas.get(t)
    )
    secoes = []
    if destaques:
        secoes.append(
            '<section class="tema destaques" id="destaques">'
            f'<h2>Destaques <small>{len(destaques)}</small></h2>'
            + "".join(_cartao(x, agora, destaque=True) for _, x in destaques)
            + "</section>"
        )
    for tema, rotulo in TEMAS:
        lista = listas.get(tema) or []
        if not lista:
            continue
        secoes.append(
            f'<section class="tema" id="{tema}">'
            f'<h2>{rotulo} <small>{len(lista)}</small></h2>'
            + "".join(_cartao(n, agora) for n in lista)
            + "</section>"
        )

    if not secoes:
        secoes.append('<p class="vazio">Não foi possível carregar notícias nesta atualização. A página será atualizada novamente amanhã.</p>')

    presentes: set[str] = set()
    for lista in listas.values():
        for n in lista:
            presentes.update(n.get("setores") or [])
    for _, x in destaques:
        presentes.update(x.get("setores") or [])
    botoes_setor = ['<button type="button" data-setor="" aria-pressed="true">Todos</button>']
    for s in SETORES:
        if s in presentes:
            botoes_setor.append(f'<button type="button" data-setor="{esc(s)}" aria-pressed="false">{esc(s)}</button>')

    atualizado = esc(data_longa(agora))
    ano = agora.astimezone(LISBOA).year
    nota = ""
    if falhas:
        nota = f"<p>Nesta atualização, {falhas} de {len(FEEDS)} fontes não responderam.</p>"

    return f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b6b4f" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1214" media="(prefers-color-scheme: dark)">
<meta name="description" content="Notícias de mercados, empresas, economia e mundo, atualizadas todos os dias.">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Finanças do Dia">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<title>Finanças do Dia — notícias de António</title>
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" href="{FAVICON}">
<script>try{{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){{document.documentElement.setAttribute('data-tema',t);}}}}catch(e){{}}</script>
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <div class="top-in">
    <div class="brand">
      <h1><a href="#topo">Finanças<span>.</span>do Dia</a></h1>
      <p class="atualizado">Atualizado em <strong>{atualizado}</strong> (Lisboa)</p>
    </div>
    <button class="tema-btn" type="button" aria-label="Mudar entre modo claro e escuro">☽</button>
  </div>
</header>
<div class="vistas" role="group" aria-label="Vistas">
  <button type="button" data-vista="noticias" aria-pressed="true">Notícias</button>
  <button type="button" data-vista="portefolio" aria-pressed="false">O meu portefólio</button>
  <button type="button" data-vista="simulador" aria-pressed="false">Simulador</button>
  <button type="button" data-vista="carteira" aria-pressed="false">Carteira</button>
</div>
<nav class="temas" aria-label="Temas">{nav}</nav>
<div class="filtros filtros-regiao" role="group" aria-label="Filtrar por região">
  <button type="button" data-filtro="tudo" aria-pressed="true">Tudo</button>
  <button type="button" data-filtro="eua" aria-pressed="false">EUA</button>
  <button type="button" data-filtro="mundo" aria-pressed="false">PT &amp; Mundo</button>
  <button type="button" data-filtro="guardados" aria-pressed="false">★ Guardados</button>
  {regiao_extras_html()}
</div>
<div class="filtros filtros-setor" role="group" aria-label="Filtrar por setor">{''.join(botoes_setor)}</div>
{filtro_empresas}
<div class="barra">
  <button type="button" class="ocultar-lidas" aria-pressed="false">Ocultar lidas</button>
  <button type="button" class="marcar-todas">Marcar todas como lidas</button>
  <button type="button" class="essencial-btn" aria-pressed="false">Só o essencial</button>
  <span class="por-ler" aria-live="polite"></span>
</div>
<main class="wrap" id="topo">
<div id="vista-noticias">
{_bloco_fecho(fecho)}
{mov_fortes}
{dividendos}
{topo_extra}
{resumo_dia}
{''.join(secoes)}
</div>
{vista_portfolio}
{vista_simulador}
{vista_carteira}
<footer class="rodape">
  <p>{total} notícias de {len(FEEDS)} fontes públicas, com foco sempre no mercado financeiro e no mercado dos EUA (Wall Street, Fed, empresas e tecnologia): AS Club, CNBC, MarketWatch, Investing.com e BBC Business, mais Jornal de Negócios, ECO e InfoMoney. Os títulos e resumos das fontes internacionais são traduzidos automaticamente para português e podem ter pequenos erros; toque num título para ler a notícia completa na fonte original. Os cartões que abrir ficam marcados como lidos neste telemóvel e pode tocar em ☆ Guardar para os ver depois em ★ Guardados; a página é atualizada duas vezes por dia, de manhã e depois do fecho de Wall Street. Pode também adicioná-la ao ecrã principal do telemóvel para a abrir como app.</p>
  {nota}
  <p>Esta página é gerada automaticamente duas vezes por dia e não tem publicidade nem rastreio.</p>
  <p>© {ano} · Página pessoal de António</p>
</footer>
{glossario_html()}
</main>
{sheet_html()}
{dados_html()}
<script>{JS}
{SIM_JS}
{CARTEIRA_JS}</script>
<script>if('serviceWorker' in navigator){{window.addEventListener('load',function(){{navigator.serviceWorker.register('sw.js').catch(function(){{}})}})}}</script>
</body>
</html>
"""
