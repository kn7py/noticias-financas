"""Planilha de dividendos (estilo getquin): meses em que cada empresa do portefólio paga, com logotipos."""
from __future__ import annotations

import concurrent.futures
import re
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from config import LISBOA, MESES_LONGOS, USER_AGENT
from util import esc

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

# (ticker, nome curto, dominio para o logotipo, meses em que costuma pagar)
DIVIDENDOS = [
    ("NVDA", "Nvidia", "nvidia.com", [3, 6, 9, 12]),
    ("AMZN", "Amazon", "amazon.com", []),
    ("MCD", "McDonald's", "mcdonalds.com", [3, 6, 9, 12]),
    ("O", "Realty Income", "realtyincome.com", list(range(1, 13))),
    ("VICI", "VICI Properties", "viciproperties.com", [1, 4, 7, 10]),
    ("HD", "Home Depot", "homedepot.com", [3, 6, 9, 12]),
    ("PEP", "PepsiCo", "pepsico.com", [1, 4, 7, 10]),
]
CORES = {
    "NVDA": "#76b900", "AMZN": "#ff9900", "MCD": "#ffc72c", "O": "#1f6fb2",
    "VICI": "#2f5e8f", "HD": "#f96302", "PEP": "#c8102e",
}


def _logo_url(dominio: str) -> str:
    return "https://www.google.com/s2/favicons?sz=64&domain=" + dominio


def descarregar_logos(destino: Path) -> dict[str, str]:
    """Guarda os logotipos em site/logos/. Devolve ticker -> caminho relativo (ou vazio se falhar)."""
    destino.mkdir(parents=True, exist_ok=True)

    def um(item: tuple[str, str, str, list[int]]) -> tuple[str, str]:
        ticker, _, dominio, _ = item
        try:
            req = urllib.request.Request(_logo_url(dominio), headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=12) as resp:
                dados = resp.read()
            if dados.startswith(b"\x89PNG") and len(dados) > 100:
                nome = f"logo-{ticker.lower()}.png"
                (destino / nome).write_bytes(dados)
                return ticker, "logos/" + nome
        except Exception:
            pass
        return ticker, ""

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(DIVIDENDOS)) as pool:
        return dict(pool.map(um, DIVIDENDOS))


def _logo_html(ticker: str, nome: str, logos: dict[str, str]) -> str:
    caminho = logos.get(ticker) or ""
    inicial = esc(nome[:1].upper())
    cor = CORES.get(ticker, "#2f6fed")
    if caminho:
        return (
            f'<span class="dv-logo" title="{esc(nome)} ({esc(ticker)})">'
            f'<img src="{esc(caminho)}" alt="{esc(nome)}" width="26" height="26" loading="lazy" '
            f'onerror="this.replaceWith(document.createTextNode(\'{inicial}\'))"></span>'
        )
    return (
        f'<span class="dv-logo dv-letra" title="{esc(nome)} ({esc(ticker)})" '
        f'style="--c:{cor}">{inicial}</span>'
    )


def planilha_html(logos: dict[str, str] | None = None) -> str:
    """Bloco escuro com 12 meses, barras e os logotipos das empresas que pagam em cada mês."""
    logos = logos or {}
    por_mes: dict[int, list[tuple[str, str, str, list[int]]]] = {m: [] for m in range(1, 13)}
    for item in DIVIDENDOS:
        for m in item[3]:
            por_mes[m].append(item)
    maximo = max((len(v) for v in por_mes.values()), default=1) or 1
    colunas = []
    for m in range(1, 13):
        empresas = por_mes[m]
        altura = int(round(18 + 78 * len(empresas) / maximo)) if empresas else 6
        tem_mensal = bool(empresas) and any(len(e[3]) == 12 for e in empresas)
        classe = "dv-bar dv-cheia" if tem_mensal else "dv-bar"
        icones = "".join(_logo_html(t, n, logos) for t, n, _, _ in empresas)
        nomes = ", ".join(f"{n} ({t})" for t, n, _, _ in empresas) or "Nenhuma empresa do portefólio paga neste mês."
        colunas.append(
            f'<button type="button" class="dv-mes" data-mes="{MESES[m - 1]}" data-nomes="{esc(nomes)}" '
            f'aria-label="Dividendos em {MESES[m - 1]}: {esc(nomes)}">'
            f'<span class="dv-plot"><i class="{classe}" style="height:{altura}%"></i></span>'
            f'<span class="dv-nome">{MESES[m - 1]}</span>'
            f'<span class="dv-logos">{icones}</span>'
            '</button>'
        )
    return (
        '<section class="dv-plan" aria-label="Calendário de dividendos">'
        '<div class="dv-topo"><h2>Calendário de dividendos</h2>'
        '<span class="dv-sub">Empresas do meu portefólio · meses de pagamento</span></div>'
        '<div class="dv-scroll"><div class="dv-grelha">' + "".join(colunas) + '</div></div>'
        '<p class="dv-nota">Realty Income (O) e VICI pagam trimestral; Nvidia, McDonald\'s, Home Depot e PepsiCo '
        'também são trimestrais (meses habituais). Amazon não paga dividendos. '
        'Toque num mês para ver os nomes.</p>'
        '</section>'
    )


def proximo_dividendo(ticker: str, agora: datetime) -> str | None:
    """Próximo mês de pagamento previsto para a empresa (None se não existir)."""
    linha = next((x for x in DIVIDENDOS if x[0] == ticker), None)
    if linha is None:
        return None
    meses = linha[3]
    if not meses:
        return "Não paga dividendos."
    hoje = agora.astimezone(LISBOA)
    for ano in (hoje.year, hoje.year + 1):
        for m in meses:
            if (ano, m) >= (hoje.year, hoje.month):
                return f"{MESES_LONGOS[m - 1]} de {ano}"
    return None


def dividendos_proximos(agora: datetime, dias: int = 7) -> list[dict]:
    """Empresas do portefólio com pagamento previsto nos próximos `dias` dias."""
    local = agora.astimezone(LISBOA)
    fim = local + timedelta(days=dias)
    meses_janela: list[tuple[int, int]] = []
    d = local.replace(day=1)
    while d.date() <= fim.date():
        meses_janela.append((d.year, d.month))
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    alertas: list[dict] = []
    for ticker, nome, _, meses in DIVIDENDOS:
        if not meses:
            continue
        for ano, m in meses_janela:
            if m in meses:
                alertas.append({
                    "ticker": ticker,
                    "nome": nome,
                    "ano": ano,
                    "mes": m,
                    "quando": f"{MESES_LONGOS[m - 1]} de {ano}",
                })
                break
    return alertas
