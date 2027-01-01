"""Blocos HTML novos da página: portefólio, filtros e atalhos (mantém pagina.py pequeno)."""
from __future__ import annotations

from config import PORTFOLIO_TICKERS
from dividendos import _logo_html, proximo_dividendo
from portfolio import PORTFOLIO, tickers_do_texto, url_cotacao
from util import esc

PRESET_LABELS = [
    ("Big Tech", "Tecnologia"),
    ("Fed & juros", "Fed & Juros"),
    ("Energia", "Energia"),
    ("Bancos", "Bancos"),
]


def _num_pt(valor: float, casas: int = 2) -> str:
    return f"{valor:,.{casas}f}".replace(",", "\u00a0").replace(".", ",")


def portfolio_html(cotacoes: list[dict]) -> str:
    """Bloco "O meu portefólio" com o último fecho das 7 empresas."""
    if not cotacoes:
        return ""
    itens = []
    for c in cotacoes:
        variacao = c["variacao"]
        classe = "sobe" if variacao >= 0 else "desce"
        sinal = "+" if variacao >= 0 else "−"
        itens.append(
            '<div class="indice">'
            f'<span>{esc(c["ticker"])} · {esc(c["nome"])}</span>'
            f'<strong>{_num_pt(c["valor"])}</strong>'
            f'<em class="{classe}">{sinal}{_num_pt(abs(variacao))}%</em>'
            '</div>'
        )
    return (
        '<section class="fecho port" aria-label="O meu portefólio">'
        '<div class="port-topo"><h2>O meu portefólio <small>último fecho</small></h2>'
        '<button type="button" class="ver-port" data-vista="portefolio">Ver página →</button></div>'
        '<div class="indices port-grid">' + "".join(itens) + '</div>'
        '</section>'
    )


def regiao_extras_html() -> str:
    """Botões de atalho dentro do filtro de região (EUA + setor) e o filtro do portefólio."""
    partes = []
    for rotulo, setor in PRESET_LABELS:
        partes.append(
            f'<button type="button" data-filtro="eua" data-preset-setor="{esc(setor)}">'
            f'EUA · {esc(rotulo)}</button>'
        )
    partes.append('<button type="button" data-filtro="portefolio" aria-pressed="false">★ Portefólio</button>')
    partes.append('<button type="button" data-filtro="ma" aria-pressed="false">Fusões &amp; aquisições</button>')
    return "".join(partes)


def empresas_filtros_html(por_tema: dict[str, list[dict]], destaques: list) -> str:
    """Fila de botões por ticker presente na página (para acompanhar uma empresa)."""
    contagem: dict[str, int] = {}
    for lista in por_tema.values():
        for n in lista:
            for t in tickers_do_texto(n.get("titulo", ""), n.get("resumo", "")):
                contagem[t] = contagem.get(t, 0) + 1
    for _, n in destaques:
        for t in tickers_do_texto(n.get("titulo", ""), n.get("resumo", "")):
            contagem[t] = contagem.get(t, 0) + 1
    if not contagem:
        return ""
    ordem = sorted(contagem, key=lambda t: (0 if t in PORTFOLIO_TICKERS else 1, -contagem[t], t))[:10]
    botoes = ['<button type="button" data-empresa="" aria-pressed="true">Todas as empresas</button>']
    for t in ordem:
        botoes.append(f'<button type="button" data-empresa="{esc(t)}" aria-pressed="false">{esc(t)}</button>')
    return (
        '<div class="filtros filtros-empresa" role="group" aria-label="Filtrar por empresa">'
        + "".join(botoes) + '</div>'
    )


def portfolio_nomes_html() -> str:
    return ", ".join(f"{n} ({t})" for t, n, _ in PORTFOLIO)


def portfolio_page_html(cotacoes: list[dict], todos_itens: list[dict], logos: dict[str, str], agora) -> str:
    """Vista "O meu portefólio": preço, variação, próximo dividendo e última notícia por empresa."""
    por_ticker = {c["ticker"]: c for c in (cotacoes or [])}
    noticia_por: dict[str, dict] = {}
    for n in todos_itens or []:
        for t in tickers_do_texto(n.get("titulo", ""), n.get("resumo", "")):
            antiga = noticia_por.get(t)
            if antiga is None or n.get("data") and (not antiga.get("data") or n["data"] > antiga["data"]):
                noticia_por[t] = n
    cartoes = []
    for ticker, nome, _ in PORTFOLIO:
        c = por_ticker.get(ticker)
        logo = _logo_html(ticker, nome, logos or {})
        if c:
            v = c["variacao"]
            preco = (
                f'<strong>{_num_pt(c["valor"])}</strong>'
                f'<em class="{"sobe" if v >= 0 else "desce"}">{"+" if v >= 0 else "−"}{_num_pt(abs(v))}%</em>'
            )
        else:
            preco = '<strong>—</strong>'
        dividendo = proximo_dividendo(ticker, agora) or "—"
        n = noticia_por.get(ticker)
        if n:
            noticia = (
                f'<a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(n["titulo"])}</a>'
            )
        else:
            noticia = '<span class="pf-sem">Sem notícia recente sobre esta empresa.</span>'
        cartoes.append(
            '<article class="pcartao">'
            f'<div class="pcab">{logo}<div><h3>{esc(nome)}</h3><span class="ptick">{esc(ticker)}</span></div></div>'
            '<div class="pdados">'
            f'<div><span class="plabel">Preço</span>{preco}</div>'
            f'<div><span class="plabel">Próximo dividendo</span><span class="pdiv">{esc(dividendo)}</span></div>'
            '</div>'
            f'<p class="pnot"><span class="plabel">Última notícia</span>{noticia}</p>'
            f'<a class="pcot" href="{esc(url_cotacao(ticker))}" target="_blank" rel="noopener noreferrer">Ver cotação ↗</a>'
            '</article>'
        )
    return (
        '<section id="vista-portfolio" hidden aria-label="O meu portefólio">'
        '<div class="pf-topo"><h2>O meu portefólio</h2>'
        '<p class="pf-sub">Preço, próximo dividendo e última notícia de cada empresa.</p></div>'
        '<div class="pf-grelha">' + "".join(cartoes) + '</div>'
        '</section>'
    )
