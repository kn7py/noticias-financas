"""Temas da semana, fecho semanal e bloco de fim de semana."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from config import LISBOA, USER_AGENT
from util import esc, sem_acentos

# Temas que contam para "Mais falado esta semana" (rótulo -> palavras sem acentos).
TOPICOS = {
    "Chips e IA": ["chips", "semicondutores", "semicondutor", "inteligencia artificial", "nvidia", "openai",
                   "anthropic", "tsmc", "broadcom", "amd", "palantir"],
    "Fed e juros": ["fed", "fomc", "reserva federal", "taxas de juro", "juros", "powell", "inflacao", "cpi", "pce"],
    "Tarifas e China": ["tarifas", "tarifa", "guerra comercial", "tregua comercial", "china", "exportacoes",
                        "controlo de exportacoes"],
    "Petróleo e energia": ["petroleo", "brent", "wti", "gnl", "gas natural", "energia", "opep", "exxon", "chevron"],
    "Big Tech": ["apple", "microsoft", "alphabet", "google", "amazon", "meta platforms", "tesla", "salesforce"],
    "Bancos": ["jpmorgan", "goldman", "morgan stanley", "bancos", "banca", "credito"],
    "Cripto": ["bitcoin", "ethereum", "cripto", "criptomoedas", "crypto"],
    "Portefólio": ["nvidia", "amazon", "mcdonald", "realty income", "vici", "home depot", "pepsico", "pepsi"],
}
PADROES = {
    rotulo: re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(pals, key=len, reverse=True)) + r")\b")
    for rotulo, pals in TOPICOS.items()
}


def temas_da_semana(noticias: list[dict], agora: datetime, quantos: int = 4) -> list[dict]:
    """Conta temas nos títulos das últimas 168 horas (todas as notícias recolhidas)."""
    limite = agora - timedelta(hours=168)
    contagem: dict[str, int] = {}
    for n in noticias:
        if n.get("data") is None or n["data"] < limite:
            continue
        alvo = sem_acentos(n.get("titulo", ""))
        for rotulo, padrao in PADROES.items():
            if padrao.search(alvo):
                contagem[rotulo] = contagem.get(rotulo, 0) + 1
    ordenados = sorted(contagem.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{"rotulo": r, "n": c} for r, c in ordenados[:quantos] if c >= 3]


def temas_html(temas: list[dict]) -> str:
    if not temas:
        return ""
    partes = " · ".join(f"{esc(t['rotulo'])} ({t['n']})" for t in temas)
    return (
        '<section class="temas-semana" aria-label="Mais falado esta semana">'
        f'<h2>Mais falado esta semana</h2><p>{partes}</p></section>'
    )


def fecho_semanal() -> list[dict]:
    """Variação semanal do S&P 500 e do Nasdaq (Yahoo Finance, sem chave)."""
    saida: list[dict] = []
    for nome, simbolo in (("S&P 500", "^GSPC"), ("Nasdaq", "^IXIC")):
        try:
            url = (
                "https://query1.finance.yahoo.com/v8/finance/chart/"
                + urllib.parse.quote(simbolo) + "?range=1mo&interval=1d"
            )
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=12) as resp:
                dados = json.loads(resp.read().decode("utf-8", "replace"))
            serie = dados["chart"]["result"][0]
            fechos = serie["indicators"]["quote"][0]["close"]
            pares = [f for f in fechos if f is not None]
            if len(pares) < 6:
                continue
            ultimo, antes = pares[-1], pares[-6]
            saida.append({"nome": nome, "variacao": (ultimo - antes) / antes * 100})
        except Exception:
            continue
    return saida


def _mini_fecho_semanal(fecho: list[dict]) -> str:
    if not fecho:
        return ""
    partes = []
    for f in fecho:
        v = f["variacao"]
        classe = "sobe" if v >= 0 else "desce"
        sinal = "+" if v >= 0 else "−"
        partes.append(f'<span>{esc(f["nome"])} <em class="{classe}">{sinal}{abs(v):.2f}%</em></span>')
    return '<p class="semana-fecho">Fecho da semana: ' + " · ".join(partes) + '</p>'


def bloco_fim_de_semana(agora: datetime, temas: list[dict], fecho: list[dict], eventos: list[dict]) -> str:
    """Bloco extra ao sábado e ao domingo: fecho semanal, temas e o que vem na semana."""
    local = agora.astimezone(LISBOA)
    if local.weekday() < 5:
        return ""
    linhas = []
    if temas:
        linhas.append("<li><strong>Temas da semana:</strong> " + ", ".join(
            f"{esc(t['rotulo'])} ({t['n']})" for t in temas) + "</li>")
    if eventos:
        from calendario import _rotulo_dia
        prox = [e for e in eventos if e["data"] >= agora][:3]
        if prox:
            linhas.append("<li><strong>O que vem a\u00ed:</strong> " + "; ".join(
                f"{_rotulo_dia(e['data'], agora)} — {esc(e['titulo'])}" for e in prox) + "</li>")
    if not fecho and not linhas:
        return ""
    return (
        '<section class="fim-semana" aria-label="Fim de semana">'
        '<h2>Fim de semana</h2>' + _mini_fecho_semanal(fecho)
        + ("<ul>" + "".join(linhas) + "</ul>" if linhas else "")
        + '</section>'
    )
