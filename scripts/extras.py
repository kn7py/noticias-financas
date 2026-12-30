"""Blocos HTML novos da página: portefólio, filtros e atalhos (mantém pagina.py pequeno)."""
from __future__ import annotations

from config import PORTFOLIO_TICKERS
from portfolio import PORTFOLIO, tickers_do_texto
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
        '<h2>O meu portefólio <small>último fecho</small></h2>'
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
