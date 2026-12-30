"""Movimentos fortes das empresas do portefólio, com a notícia mais ligada."""
from __future__ import annotations

from portfolio import TICKERS_PORTFOLIO, tickers_do_texto
from util import esc, sem_acentos

LIMITE = 2.5  # % de variação no dia para avisar


def _e_port(item: dict) -> bool:
    return any(t in TICKERS_PORTFOLIO for t in tickers_do_texto(item.get("titulo", ""), item.get("resumo", "")))


def movimentos_fortes(cotacoes: list[dict], itens: list[dict], limite: float = LIMITE) -> list[dict]:
    """Devolve as empresas do portefólio que variaram mais de `limite`% no dia, com notícia ligada."""
    saida: list[dict] = []
    for c in cotacoes:
        if abs(c.get("variacao", 0)) < limite:
            continue
        ticker = c["ticker"]
        noticia = None
        for n in itens:
            if n is None:
                continue
            if ticker in tickers_do_texto(n.get("titulo", ""), n.get("resumo", "")):
                noticia = n
                break
        saida.append({
            "ticker": ticker,
            "nome": c.get("nome", ticker),
            "variacao": c["variacao"],
            "noticia": noticia,
        })
    saida.sort(key=lambda x: -abs(x["variacao"]))
    return saida


def bloco_movimentos(cotacoes: list[dict], itens: list[dict], limite: float = LIMITE) -> str:
    """Faixa no topo só quando alguma empresa do portefólio mexe mais de 2,5% no dia."""
    movs = movimentos_fortes(cotacoes, itens, limite)
    if not movs:
        return ""
    linhas = []
    for m in movs[:3]:
        v = m["variacao"]
        classe = "sobe" if v >= 0 else "desce"
        sinal = "+" if v >= 0 else "−"
        noticia = m["noticia"]
        if noticia:
            extra = (
                f' <a href="{esc(noticia["link"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(noticia["titulo"])}</a>'
            )
        else:
            extra = ""
        linhas.append(
            f'<li><span class="mv-tick">{esc(m["ticker"])}</span> {esc(m["nome"])} '
            f'<em class="{classe}">{sinal}{abs(v):.2f}%</em>{extra}</li>'
        )
    return (
        '<section class="mov-fortes" aria-label="Movimentos fortes do portefólio">'
        '<h2>Movimentos fortes das suas empresas</h2><ul>' + "".join(linhas) + '</ul></section>'
    )
