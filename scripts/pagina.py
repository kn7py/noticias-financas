"""Gera o HTML final da página única."""
from __future__ import annotations

from datetime import datetime

from config import FEEDS, LISBOA, MESES_LONGOS, TEMAS
from estilos import CSS, FAVICON, JS
from util import data_longa, esc, hora_curta, iso_local, url_imagem_leve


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


def gerar_html(por_tema: dict[str, list[dict]], agora: datetime, total: int, falhas: int, fecho: list[dict] | None = None) -> str:
    nav = "".join(
        f'<a href="#{t}">{rotulo}</a>' for t, rotulo in TEMAS if por_tema.get(t)
    )
    secoes = []
    for tema, rotulo in TEMAS:
        lista = por_tema.get(tema) or []
        if not lista:
            continue
        cartoes = []
        for n in lista:
            resumo = f'<p class="resumo">{esc(n["resumo"])}</p>' if n["resumo"] else ""
            etiquetas = "".join(f'<span class="setor">{esc(s)}</span>' for s in (n.get("setores") or []))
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
            cartoes.append(
                f'<article class="noticia" data-regiao="{regiao}">'
                f'<h3><a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">{esc(n["titulo"])}</a></h3>'
                f'{foto}'
                f'{resumo}'
                '<p class="meta">'
                f'<span class="fonte">{esc(n["fonte"])}</span>'
                '<span class="sep">·</span>'
                f'<time datetime="{iso_local(n["data"])}">{esc(hora_curta(n["data"], agora))}</time>'
                f'{etiquetas}'
                '<span class="lida-tag">Lida</span>'
                '</p>'
                + (
                    '<p class="outras">Também em: '
                    + ", ".join(
                        f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{esc(fonte)}</a>'
                        for fonte, link in n.get("outras", [])
                    )
                    + '</p>'
                    if n.get("outras") else ""
                )
                + '</article>'
            )
        secoes.append(
            f'<section class="tema" id="{tema}">'
            f'<h2>{rotulo} <small>{len(lista)}</small></h2>'
            + "".join(cartoes)
            + "</section>"
        )

    if not secoes:
        secoes.append('<p class="vazio">Não foi possível carregar notícias nesta atualização. A página será atualizada novamente amanhã.</p>')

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
<title>Finanças do Dia — notícias de António</title>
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
<nav class="temas" aria-label="Temas">{nav}</nav>
<div class="filtros" role="group" aria-label="Filtrar por regi\u00e3o">
  <button type="button" data-filtro="tudo" aria-pressed="true">Tudo</button>
  <button type="button" data-filtro="eua" aria-pressed="false">EUA</button>
  <button type="button" data-filtro="mundo" aria-pressed="false">PT &amp; Mundo</button>
</div>
<main class="wrap" id="topo">
{_bloco_fecho(fecho)}
{''.join(secoes)}
<footer class="rodape">
  <p>{total} notícias de {len(FEEDS)} fontes públicas, com foco no mercado dos EUA (Wall Street, Fed, empresas e tecnologia): CNBC, MarketWatch, Investing.com e BBC Business, mais Jornal de Negócios, ECO e InfoMoney. Os títulos e resumos das fontes internacionais são traduzidos automaticamente para português e podem ter pequenos erros; toque num título para ler a notícia completa na fonte original. Os cartões que abrir ficam marcados como lidos neste telemóvel; a página é atualizada duas vezes por dia, de manhã e depois do fecho de Wall Street.</p>
  {nota}
  <p>Esta página é gerada automaticamente duas vezes por dia e não tem publicidade nem rastreio.</p>
  <p>© {ano} · Página pessoal de António</p>
</footer>
</main>
<script>{JS}</script>
</body>
</html>
"""
