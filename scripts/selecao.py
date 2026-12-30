"""Seleção de candidatos por tema: remove duplicados e dá prioridade aos EUA e ao AS Club."""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from config import (
    CANDIDATOS_POR_FONTE, CANDIDATOS_POR_TEMA, FONTES_PRIORITARIAS, JANELA_FALLBACK_HORAS,
    JANELA_HORAS, TEMAS,
)
from filtros import e_dos_eua
from util import sem_acentos


def chave_dedup(titulo: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", sem_acentos(titulo))[:70]


def _prioritaria(fonte: str, titulo: str, resumo: str) -> bool:
    """Fontes prioritárias: mercado dos EUA e AS Club."""
    return fonte in FONTES_PRIORITARIAS or e_dos_eua(fonte, titulo, resumo)


def selecionar(noticias: list[dict], agora: datetime) -> dict[str, list[dict]]:
    # Ordena por data (mais recentes primeiro) e remove duplicados.
    noticias.sort(key=lambda n: n["data"], reverse=True)
    vistos: set[str] = set()
    unicas = []
    for n in noticias:
        k = chave_dedup(n["titulo"])
        klink = n["link"].split("?")[0].rstrip("/")
        if k in vistos or klink in vistos:
            continue
        vistos.add(k)
        vistos.add(klink)
        unicas.append(n)

    por_tema: dict[str, list[dict]] = {t: [] for t, _ in TEMAS}
    for tema, _ in TEMAS:
        candidatos = [n for n in unicas if n["tema"] == tema]
        limite = agora - timedelta(hours=JANELA_HORAS)
        dentro = [n for n in candidatos if n["data"] >= limite]
        if not dentro:
            limite = agora - timedelta(hours=JANELA_FALLBACK_HORAS)
            dentro = [n for n in candidatos if n["data"] >= limite]
        # Mercado dos EUA primeiro; depois português; depois mais recentes.
        dentro.sort(key=lambda n: (
            0 if _prioritaria(n["fonte"], n["titulo"], n.get("resumo", "")) else 1,
            0 if e_dos_eua(n["fonte"], n["titulo"], n.get("resumo", "")) else 1,
            0 if n["idioma"] == "pt" else 1,
            -n["data"].timestamp(),
        ))
        # Limita por fonte para o resumo ser variado.
        por_fonte: dict[str, list[dict]] = {}
        escolhidas: list[dict] = []
        for n in dentro:
            if len(por_fonte.get(n["fonte"], [])) >= CANDIDATOS_POR_FONTE:
                continue
            por_fonte.setdefault(n["fonte"], []).append(n)
            escolhidas.append(n)
            if len(escolhidas) >= CANDIDATOS_POR_TEMA:
                break
        por_tema[tema] = escolhidas
    return por_tema
