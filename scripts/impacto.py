"""Selo de movimento invulgar, linha "Porque importa" e ligação à cotação."""
from __future__ import annotations

import re

from portfolio import PADROES_TICKER, TICKERS_PORTFOLIO, tickers_do_texto, url_cotacao
from util import esc, sem_acentos

RADAR = [
    ("Perto de máximos", "max", [r"record(e|es)? (historico|de sempre)", r"maximo historico", r"maximos historicos",
                                r"all[- ]time high", r"novo maximo", r"novos maximos"]),
    ("Subida forte", "sobe", [r"\bdispara(m|do|da)?\b", r"\bsobe(m)?\b", r"\bsobem\b", r"\bsalta(m)?\b",
                              r"\bvaloriza(m)?\b", r"\brally", r"\bsurge(s|d)?\b", r"\bsoar(s|ed)?\b",
                              r"\bjump(s|ed)?\b", r"\bsurge\b"]),
    ("Queda forte", "desce", [r"\bafunda(m)?\b", r"\bcai(u|em)?\b", r"\bcaem\b", r"\bdesaba(m)?\b",
                              r"\btomba(m)?\b", r"\btombam\b", r"\bdespenca(m)?\b", r"\bplunge(s|d)?\b",
                              r"\btumble(s|d)?\b", r"\bslump(s|ed)?\b", r"\bcrash", r"\bselloff\b",
                              r"\bsell-off\b", r"\bmergulha(m)?\b"]),
    ("Volatilidade", "vol", [r"\bvolatil(idade)?\b", r"\bvolatile\b", r"\bturbulencia\b",
                             r"\boscila(m)?\b", r"\bswing\b"]),
]


def _alvo(item: dict) -> str:
    return sem_acentos(f"{item.get('titulo', '')} {item.get('resumo', '')[:200]}")


def radar(item: dict) -> list[tuple[str, str]]:
    """Devolve até dois selos de movimento invulgar com base nas palavras do título."""
    alvo = sem_acentos(item.get("titulo", ""))
    saida: list[tuple[str, str]] = []
    for rotulo, classe, padroes in RADAR:
        if any(re.search(p, alvo) for p in padroes):
            saida.append((rotulo, classe))
        if len(saida) >= 2:
            break
    return saida


def badges_html(item: dict) -> str:
    marcas = radar(item)
    if not marcas:
        return ""
    return "".join(f'<span class="radar radar-{c}">{esc(r)}</span>' for r, c in marcas)


_REGRAS_IMPORTA = [
    (r"\b(fed|fomc|reserva federal|powell|taxas de juro|juros|inflacao|cpi|pce|payrolls|emprego|desemprego)\b",
     "Mexe com as taxas de juro e com o apetite por risco."),
    (r"\b(chips|semicondutores|semicondutor|inteligencia artificial|ia|nvidia|openai|anthropic|alphabet|google|microsoft|amazon|meta|oracle|palantir|broadcom|amd|intel|tsmc)\b",
     "Pesa nas tecnológicas e no setor dos chips."),
    (r"\b(petroleo|brent|wti|gnl|gas natural|energia|exxon|chevron|galp|opep)\b",
     "Influencia a energia e os custos das empresas."),
    (r"\b(tarifas|tarifa|tariffs|guerra comercial|tregua comercial|exportacoes|importacoes|controlo de exportacoes)\b",
     "Pode mudar preços e margens das empresas."),
    (r"\b(bancos|banco|banca|jpmorgan|goldman|morgan stanley|wells fargo|citigroup|credito)\b",
     "Mostra a saúde do crédito e dos bancos."),
    (r"\b(cripto|bitcoin|ethereum|crypto)\b",
     "Segue o apetite por risco no mercado cripto."),
]


def porque_importa(item: dict) -> str:
    """Uma linha curta que explica o efeito no mercado (por regras, sem resumo da notícia)."""
    if e_portfolio(item):
        return "Diz respeito a uma empresa do seu portefólio."
    alvo = _alvo(item)
    for padrao, frase in _REGRAS_IMPORTA:
        if re.search(padrao, alvo):
            return frase
    return "Ajuda a medir o rumo do mercado."


def porque_html(item: dict) -> str:
    return f'<p class="porque"><strong>Porque importa:</strong> {esc(porque_importa(item))}</p>'


def empresas_html(item: dict) -> str:
    """Chips de empresa (para filtrar) e ligação gratuita à cotação."""
    tickers = tickers_do_texto(item.get("titulo", ""), item.get("resumo", ""))
    if not tickers:
        return ""
    partes = []
    for t in tickers[:2]:
        partes.append(f'<button class="ticker" type="button" data-empresa="{esc(t)}">{esc(t)}</button>')
    primeiro = tickers[0]
    partes.append(
        f'<a class="cotacao" href="{esc(url_cotacao(primeiro))}" target="_blank" rel="noopener noreferrer">'
        f'Ver cota\u00e7\u00e3o \u2197</a>'
    )
    return "".join(partes)


def empresas_atributo(item: dict) -> str:
    return "|".join(tickers_do_texto(item.get("titulo", ""), item.get("resumo", "")))


def e_portfolio(item: dict) -> bool:
    return any(t in TICKERS_PORTFOLIO for t in tickers_do_texto(item.get("titulo", ""), item.get("resumo", "")))


PADRAO_MA = re.compile(
    r"\b(fusao|fusoes|aquisicao|aquisicoes|takeover|merger|mergers|acquisition|acquisitions|"
    r"acquires?|acquired|buyout|oferta publica|opa|compra|comprou|compram|adquire|adquiriu)\b"
)


def e_ma(item: dict) -> bool:
    """Verdadeiro para notícias de fusões, aquisições ou compras de empresas."""
    alvo = sem_acentos(f"{item.get('titulo', '')} {item.get('resumo', '')[:200]}")
    return bool(PADRAO_MA.search(alvo))


def ma_atributo(item: dict) -> str:
    return ' data-ma="1"' if e_ma(item) else ""
