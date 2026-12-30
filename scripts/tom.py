"""Tom das notícias (positivo, negativo ou neutro) por palavras, sobretudo para o portefólio."""
from __future__ import annotations

import re

from util import esc, sem_acentos

POSITIVAS = {
    "sobe", "sobem", "subiu", "subiram", "subida", "dispara", "disparam", "saltam", "salta", "salto",
    "valoriza", "valorizam", "recupera", "recuperam", "lucro", "lucros", "supera", "superam", "bate",
    "batem", "recorde", "recordes", "maximos", "maximo", "ganha", "ganham", "ganhos", "alta", "forte",
    "fortes", "aprova", "aprovado", "acordo", "melhora", "melhoram", "cresce", "crescem", "aumenta",
    "aumentam", "eleva", "elevam", "promove", "expande", "upgrade", "surge", "jump", "jumps",
    "rise", "rises", "gain", "gains", "beat", "beats", "record", "profit", "profits", "strong", "rally",
    "soar", "soars", "boost", "boosts", "approval", "approved", "upbeat", "outperform",
}
NEGATIVAS = {
    "cai", "caem", "caiu", "cairam", "queda", "quedas", "afunda", "afundam", "desaba", "desabam",
    "tomba", "tombam", "despenca", "despencam", "recua", "recuam", "prejuizo", "prejuizos", "perde",
    "perdem", "perda", "perdas", "corta", "cortam", "corte", "cortes", "despede", "despedimento",
    "despedimentos", "falha", "falham", "falhas", "multa", "multado", "investigacao", "processo",
    "aviso", "alertas", "alerta", "fraco", "fraca", "fragil", "minimos", "minimo", "pior", "risco",
    "riscos", "down", "fall", "falls", "drop", "drops", "plunge", "plunges", "slump", "slumps", "loss",
    "losses", "cut", "cuts", "layoffs", "miss", "misses", "lawsuit", "probe", "warning", "weak",
    "selloff", "sell-off", "tumble", "tumbles", "crash", "downgrade", "slashes",
}
_POS = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(POSITIVAS, key=len, reverse=True)) + r")\b")
_NEG = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(NEGATIVAS, key=len, reverse=True)) + r")\b")


def pontuacao(titulo: str, resumo: str = "") -> int:
    """Conta palavras positivas (título vale 2) e negativas (título vale 2)."""
    t = sem_acentos(titulo or "")
    r = sem_acentos((resumo or "")[:300])
    return (
        2 * (len(_POS.findall(t)) - len(_NEG.findall(t)))
        + (len(_POS.findall(r)) - len(_NEG.findall(r)))
    )


def tom(titulo: str, resumo: str = "") -> str:
    p = pontuacao(titulo, resumo)
    if p >= 2:
        return "positivo"
    if p <= -2:
        return "negativo"
    return "neutro"


def tom_badge_html(item: dict) -> str:
    t = tom(item.get("titulo", ""), item.get("resumo", ""))
    if t == "neutro":
        return f'<span class="tom tom-neutro" title="Tom da notícia">• Neutro</span>'
    if t == "positivo":
        return f'<span class="tom tom-pos" title="Tom da notícia">▲ Positivo</span>'
    return f'<span class="tom tom-neg" title="Tom da notícia">▼ Negativo</span>'


def resumo_tons(itens: list[dict]) -> dict[str, int]:
    contagem = {"positivo": 0, "negativo": 0, "neutro": 0}
    for n in itens:
        contagem[tom(n.get("titulo", ""), n.get("resumo", ""))] += 1
    return contagem


def linha_tons(itens: list[dict]) -> str:
    c = resumo_tons(itens)
    return (
        f'<p class="tons">Tom das notícias: '
        f'<span class="tom tom-pos">▲ {c["positivo"]} positivo(s)</span> '
        f'<span class="tom tom-neutro">• {c["neutro"]} neutro(s)</span> '
        f'<span class="tom tom-neg">▼ {c["negativo"]} negativo(s)</span></p>'
    )
