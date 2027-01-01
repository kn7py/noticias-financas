"""Portefólio do António, deteção de empresas e cotações gratuitas (Yahoo Finance)."""
from __future__ import annotations

import concurrent.futures
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from config import USER_AGENT
from util import sem_acentos

# (ticker, nome curto, palavras que identificam a empresa nos títulos)
PORTFOLIO = [
    ("NVDA", "Nvidia", ["nvidia"]),
    ("AMZN", "Amazon", ["amazon.com", "amazon"]),
    ("MCD", "McDonald's", ["mcdonald's", "mcdonalds", "mcdonald", "mcd"]),
    ("O", "Realty Income", ["realty income"]),
    ("VICI", "VICI Properties", ["vici properties", "vici"]),
    ("HD", "Home Depot", ["home depot", "homedepot"]),
    ("PEP", "PepsiCo", ["pepsico", "pepsi"]),
]
TICKERS_PORTFOLIO = {t for t, _, _ in PORTFOLIO}

# Outras empresas conhecidas: ligação "Ver cotação" (ticker -> palavras).
TICKERS = {
    "NVDA": ["nvidia"], "AMZN": ["amazon.com", "amazon"], "MCD": ["mcdonald's", "mcdonalds", "mcdonald", "mcd"],
    "O": ["realty income"], "VICI": ["vici properties", "vici"], "HD": ["home depot", "homedepot"],
    "PEP": ["pepsico", "pepsi"], "AAPL": ["apple"], "MSFT": ["microsoft"], "GOOGL": ["alphabet", "google"],
    "META": ["meta platforms"], "TSLA": ["tesla"], "AVGO": ["broadcom"], "INTC": ["intel"], "AMD": ["amd"],
    "QCOM": ["qualcomm"], "TSM": ["tsmc"], "ORCL": ["oracle"], "PLTR": ["palantir"], "CRM": ["salesforce"],
    "JPM": ["jpmorgan", "jp morgan"], "GS": ["goldman sachs", "goldman"], "MS": ["morgan stanley"],
    "BRK-B": ["berkshire hathaway", "berkshire"], "BA": ["boeing"], "XOM": ["exxon mobil", "exxon"],
    "CVX": ["chevron"], "NFLX": ["netflix"], "MRNA": ["moderna"], "PFE": ["pfizer"], "HOOD": ["robinhood"],
    "VST": ["vistra"], "NBIS": ["nebius"], "GALP.LS": ["galp"],
}
PADROES_TICKER = {
    ticker: re.compile(r"\b(?:" + "|".join(re.escape(sem_acentos(p)) for p in sorted(pals, key=len, reverse=True)) + r")\b")
    for ticker, pals in TICKERS.items()
}


def tickers_do_texto(titulo: str, resumo: str = "") -> list[str]:
    """Devolve os tickers conhecidos referidos no título e no resumo (pela ordem de TICKERS)."""
    alvo = sem_acentos(f"{titulo} {resumo[:300]}")
    return [ticker for ticker, padrao in PADROES_TICKER.items() if padrao.search(alvo)]


def e_do_portfolio(titulo: str, resumo: str = "") -> bool:
    return any(t in TICKERS_PORTFOLIO for t in tickers_do_texto(titulo, resumo))


def url_cotacao(ticker: str) -> str:
    return "https://finance.yahoo.com/quote/" + urllib.parse.quote(ticker) + "/"


def cotacoes_portfolio() -> list[dict]:
    """Último fecho e variação do dia de cada empresa do portefólio (Yahoo Finance, sem chave)."""
    def uma(item: tuple[str, str, list[str]]) -> dict | None:
        ticker, nome, _ = item
        try:
            url = (
                "https://query1.finance.yahoo.com/v8/finance/chart/"
                + urllib.parse.quote(ticker) + "?range=5d&interval=1d"
            )
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=12) as resp:
                dados = json.loads(resp.read().decode("utf-8", "replace"))
            serie = dados["chart"]["result"][0]
            fechos = serie["indicators"]["quote"][0]["close"]
            pares = [(m, f) for m, f in zip(serie["timestamp"], fechos) if f is not None]
            if len(pares) < 2 or not pares[-2][1]:
                return None
            marca, fecho = pares[-1]
            anterior = pares[-2][1]
            return {
                "ticker": ticker,
                "nome": nome,
                "valor": fecho,
                "variacao": (fecho - anterior) / anterior * 100,
                "data": datetime.fromtimestamp(marca, tz=timezone.utc),
            }
        except Exception:
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(PORTFOLIO)) as pool:
        return [r for r in pool.map(uma, PORTFOLIO) if r]
