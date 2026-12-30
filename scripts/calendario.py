"""Calendário de eventos: resultados de empresas, decisões da Fed e dados dos EUA (fontes gratuitas)."""
from __future__ import annotations

import csv
import io
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone

from config import LISBOA, USER_AGENT
from portfolio import PORTFOLIO, TICKERS_PORTFOLIO
from util import esc

EARNINGS_URL = "https://www.alphavantage.co/query?function=EARNINGS_CALENDAR&horizon=3month&apikey=demo"
FF_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
FED_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"

# Grandes empresas cujos resultados interessam ao mercado (ticker -> nome curto).
GRANDES = {
    "AAPL": "Apple", "MSFT": "Microsoft", "GOOGL": "Alphabet", "AMZN": "Amazon", "META": "Meta",
    "TSLA": "Tesla", "NVDA": "Nvidia", "AVGO": "Broadcom", "JPM": "JPMorgan", "XOM": "Exxon",
    "NFLX": "Netflix", "ORCL": "Oracle", "CRM": "Salesforce", "AMD": "AMD", "INTC": "Intel", "PLTR": "Palantir",
}
MACRO = re.compile(
    r"(cpi|core cpi|non-farm|nonfarm|unemployment|fomc|federal funds|interest rate|gdp|pce|core pce|"
    r"retail sales|ism|jobless|claims|consumer confidence|producer prices|ppi)",
    re.I,
)
NOMES_PORTFOLIO = {t: n for t, n, _ in PORTFOLIO}
MESES_EN = {"January": 1, "March": 3, "April": 4, "June": 6, "July": 7, "September": 9,
            "October": 10, "November": 11, "December": 12}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


def _obter(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _resultados(agora: datetime, limite: datetime) -> list[dict]:
    saida: list[dict] = []
    try:
        texto = _obter(EARNINGS_URL, 25).decode("utf-8", "replace")
        leitor = csv.DictReader(io.StringIO(texto))
        for linha in leitor:
            ticker = (linha.get("symbol") or "").strip().upper()
            if ticker not in TICKERS_PORTFOLIO and ticker not in GRANDES:
                continue
            try:
                dia = datetime.strptime((linha.get("reportDate") or "").strip(), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            if not (agora - timedelta(hours=12) <= dia <= limite):
                continue
            nome = NOMES_PORTFOLIO.get(ticker) or GRANDES.get(ticker) or ticker
            estimativa = (linha.get("estimate") or "").strip()
            moeda = (linha.get("currency") or "USD").strip().upper()
            est_txt = ""
            if estimativa:
                try:
                    valor = float(estimativa)
                    simbolo = "$" if moeda == "USD" else moeda + " "
                    valor_txt = f"{valor:.2f}".replace(".", ",")
                    est_txt = f"lucro est. {valor_txt} {simbolo}/a\u00e7\u00e3o"
                except ValueError:
                    est_txt = ""
            saida.append({
                "data": dia, "tipo": "Resultado", "titulo": f"{nome} ({ticker})",
                "portfolio": ticker in TICKERS_PORTFOLIO, "ticker": ticker, "estimativa": est_txt,
            })
    except Exception:
        pass
    return saida


def _macro_us() -> list[dict]:
    saida: list[dict] = []
    try:
        dados = json.loads(_obter(FF_URL, 20).decode("utf-8", "replace"))
        for e in dados:
            if e.get("country") != "USD" or e.get("impact") != "High" or not MACRO.search(e.get("title", "")):
                continue
            try:
                data = datetime.fromisoformat(e["date"]).astimezone(timezone.utc)
            except Exception:
                continue
            saida.append({"data": data, "tipo": "Dados", "titulo": e["title"], "portfolio": False})
    except Exception:
        pass
    return saida


def _fed() -> list[dict]:
    saida: list[dict] = []
    try:
        texto = _obter(FED_URL, 20).decode("utf-8", "replace")
        texto = re.sub(r"<[^>]+>", " ", texto)
        texto = re.sub(r"\s+", " ", texto)
        for ano in (datetime.now(timezone.utc).year, datetime.now(timezone.utc).year + 1):
            m = re.search(rf"{ano} FOMC Meetings(.+?)(?:\d{{4}} FOMC Meetings|\* The|$)", texto)
            if not m:
                continue
            for mes, dias in re.findall(
                r"(January|March|April|June|July|September|October|November|December)\s+(\d{1,2})(?:-(\d{1,2}))?", m.group(1)
            ):
                fim = int(dias[1] or dias[0])
                try:
                    data = datetime(ano, MESES_EN[mes], fim, tzinfo=timezone.utc)
                except (KeyError, ValueError):
                    continue
                saida.append({"data": data, "tipo": "Fed", "titulo": "Decisão da Fed (FOMC)", "portfolio": False})
    except Exception:
        pass
    return saida


def eventos_proximos(agora: datetime, dias: int = 45) -> list[dict]:
    """Próximos eventos (resultados, Fed, dados dos EUA). Em falha devolve lista vazia."""
    limite = agora + timedelta(days=dias)
    eventos = _resultados(agora, limite) + _macro_us() + _fed()
    # Remove eventos antigos e repetidos.
    vistos: set[str] = set()
    unicos: list[dict] = []
    for e in sorted(eventos, key=lambda x: (x["data"], 0 if x["portfolio"] else 1)):
        if e["data"] < agora - timedelta(hours=12) or e["data"] > limite:
            continue
        chave = f"{e['data']:%Y-%m-%d}|{e['titulo']}"
        if chave in vistos:
            continue
        vistos.add(chave)
        unicos.append(e)
    return unicos


def _rotulo_dia(data: datetime, agora: datetime) -> str:
    local = data.astimezone(LISBOA)
    hoje = agora.astimezone(LISBOA).date()
    if local.date() == hoje:
        return f"Hoje, {local:%H:%M}"
    if local.date() == hoje + timedelta(days=1):
        return "Amanhã"
    return f"{DIAS[local.weekday()]}, {local.day} {MESES[local.month - 1]}"


def bloco_eventos(eventos: list[dict], agora: datetime, maximo: int = 6) -> str:
    if not eventos:
        return ""
    escolhidos = list(eventos[:maximo])
    # Garante pelo menos um resultado do portefólio no bloco, mantendo a ordem por data.
    if not any(e.get("portfolio") for e in escolhidos):
        carteira = next((e for e in eventos if e.get("portfolio")), None)
        if carteira:
            escolhidos = sorted(escolhidos[:-1] + [carteira], key=lambda x: x["data"])
    linhas = []
    for e in escolhidos:
        etiqueta = "★ " if e.get("portfolio") else ""
        linhas.append(
            f'<li><time>{esc(_rotulo_dia(e["data"], agora))}</time> '
            f'<span class="evt evt-{esc(e["tipo"].lower())}">{esc(e["tipo"])}</span> '
            f'{etiqueta}{esc(e["titulo"])}'
            + (f' <small class="est">{esc(e["estimativa"])}</small>' if e.get("estimativa") else "")
            + '</li>'
        )
    return (
        '<section class="calendario" aria-label="Calendário de mercado">'
        '<h2>Calendário do mercado</h2><ul>' + "".join(linhas) + '</ul>'
        '<p class="nota-calc">★ empresa do seu portefólio · datas previstas</p>'
        '</section>'
    )
