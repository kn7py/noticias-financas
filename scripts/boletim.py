#!/usr/bin/env python3
"""Boletim semanal por email: portefólio, mercado, temas e calendário (Resend, grátis)."""
from __future__ import annotations

import html
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

from calendario import _rotulo_dia, eventos_proximos
from config import LISBOA, SITE_URL
from dividendos import dividendos_proximos
from noticias import agrupar, montar_selecao, recolher, selecionar, traduzir_itens
from portfolio import TICKERS_PORTFOLIO, cotacoes_portfolio, tickers_do_texto, url_cotacao
from semana import temas_da_semana
from tom import linha_tons

RESEND_URL = "https://api.resend.com/emails"


def _esc(t: str) -> str:
    return html.escape(t or "", quote=True)


def _num(valor: float) -> str:
    return f"{valor:,.2f}".replace(",", "\u00a0").replace(".", ",")


def _e_port(item: dict) -> bool:
    return any(t in TICKERS_PORTFOLIO for t in tickers_do_texto(item.get("titulo", ""), item.get("resumo", "")))


def _linhas(itens: list[dict], com_resumo: bool = False) -> str:
    partes = []
    for n in itens:
        extra = f'<br><span style="color:#5d646b;font-size:13px">{_esc(n["resumo"])}</span>' if com_resumo and n.get("resumo") else ""
        partes.append(
            '<li style="margin:0 0 10px">'
            f'<a href="{_esc(n["link"])}" style="color:#0b6b4f;font-weight:700;text-decoration:none">{_esc(n["titulo"])}</a>'
            f'<br><span style="color:#5d646b;font-size:12px">{_esc(n["fonte"])}</span>{extra}</li>'
        )
    return '<ul style="padding:0 0 0 18px;margin:0">' + "".join(partes) + "</ul>" if partes else ""


def corpo_email(por_tema: dict[str, list[dict]], agora: datetime, noticias: list[dict], extras: dict) -> str:
    todos = [n for t in ("mercados", "empresas", "economia", "mundo") for n in por_tema.get(t, [])]
    carteira = [n for n in todos if _e_port(n)][:8]
    outros = [n for n in todos if not _e_port(n)][:8]
    cotacoes = extras.get("portfolio") or []
    linhas_cot = ""
    if cotacoes:
        celulas = "".join(
            f'<td style="padding:6px 8px;border-bottom:1px solid #e3e5e2">'
            f'<b>{_esc(c["ticker"])}</b> · {_esc(c["nome"])}<br>'
            f'{_num(c["valor"])} <span style="color:{"#0b6b4f" if c["variacao"] >= 0 else "#b3261e"};font-weight:700">'
            f'{"+" if c["variacao"] >= 0 else "−"}{abs(c["variacao"]):.2f}%</span></td>'
            for c in cotacoes
        )
        linhas_cot = (
            '<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">O meu portefólio</h2>'
            '<table style="width:100%;border-collapse:collapse;font-size:14px">' + celulas + "</table>"
        )
    temas = extras.get("temas") or []
    temas_txt = ", ".join(f"{_esc(t['rotulo'])} ({t['n']})" for t in temas)
    eventos = [e for e in (extras.get("eventos") or []) if e["data"] >= agora][:6]
    evts = ""
    if eventos:
        evts = (
            '<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">Agenda</h2><ul style="padding:0 0 0 18px;margin:0">'
            + "".join(
                f'<li style="margin:0 0 6px;font-size:14px"><b>{_esc(_rotulo_dia(e["data"], agora))}</b> — '
                f'{"★ " if e.get("portfolio") else ""}{_esc(e["titulo"])}'
                + (f' — {_esc(e["estimativa"])}' if e.get("estimativa") else "")
                + f' <span style="color:#5d646b">({_esc(e["tipo"])})</span></li>'
                for e in eventos
            ) + "</ul>"
        )
    limite7 = agora + timedelta(days=7)
    alertas_res = [
        e for e in (extras.get("eventos") or [])
        if e.get("portfolio") and e.get("tipo") == "Resultado"
        and agora <= e["data"] <= limite7
    ]
    alertas_div = dividendos_proximos(agora, 7)
    partes_al: list[str] = []
    for e in alertas_res:
        partes_al.append(
            f'<li style="margin:0 0 6px;font-size:14px"><b>{_esc(_rotulo_dia(e["data"], agora))}</b> — '
            f'resultados de {_esc(e["titulo"])}'
            + (f' <span style="color:#5d646b">({_esc(e["estimativa"])})</span>' if e.get("estimativa") else "")
            + '</li>'
        )
    for d in alertas_div:
        partes_al.append(
            f'<li style="margin:0 0 6px;font-size:14px"><b>{_esc(d["quando"])}</b> — '
            f'dividendo de {_esc(d["nome"])} ({_esc(d["ticker"])}) <span style="color:#5d646b">(previsto)</span></li>'
        )
    alertas = ""
    if partes_al:
        alertas = (
            '<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">Alertas dos próximos 7 dias</h2>'
            '<ul style="padding:0 0 0 18px;margin:0">' + "".join(partes_al) + "</ul>"
        )
    return (
        '<div style="font-family:-apple-system,Segoe UI,Arial,sans-serif;color:#16181a;line-height:1.5;max-width:640px;margin:0 auto">'
        f'<h1 style="font-size:22px;margin:0 0 4px">Finanças do Dia <span style="color:#0b6b4f">·</span> boletim semanal</h1>'
        f'<p style="color:#5d646b;font-size:13px;margin:0 0 6px">Semana de {agora.astimezone(LISBOA):%d/%m/%Y} · '
        f'<a href="{_esc(SITE_URL)}" style="color:#0b6b4f">abrir o site</a></p>'
        + linhas_cot
        + alertas
        + '<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">Empresas do seu portefólio</h2>'
        + (linha_tons(carteira) if carteira else "")
        + (_linhas(carteira, True) or '<p style="color:#5d646b;font-size:14px">Sem notícias novas sobre o portefólio esta semana.</p>')
        + '<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">Mercado</h2>'
        + _linhas(outros)
        + (f'<h2 style="color:#0b6b4f;font-size:15px;letter-spacing:.04em;text-transform:uppercase;margin:22px 0 6px">Mais falado esta semana</h2><p style="font-size:14px;margin:0">{temas_txt}</p>' if temas_txt else "")
        + evts
        + f'<p style="color:#5d646b;font-size:12px;margin:24px 0 0">Ligações às cotações: '
        + ", ".join(f'<a href="{_esc(url_cotacao(t))}" style="color:#0b6b4f">{_esc(t)}</a>' for t in sorted(TICKERS_PORTFOLIO))
        + '</p></div>'
    )


def enviar(assunto: str, corpo: str) -> bool:
    chave = os.environ.get("RESEND_API_KEY", "").strip()
    para = [p.strip() for p in os.environ.get("EMAIL_TO", "").split(",") if p.strip()]
    if not chave or not para:
        print("[email] RESEND_API_KEY ou EMAIL_TO em falta: boletim não enviado.", file=sys.stderr)
        return False
    de = os.environ.get("EMAIL_FROM", "Finanças do Dia <onboarding@resend.dev>").strip()
    dados = json.dumps({"from": de, "to": para, "subject": assunto, "html": corpo}).encode("utf-8")
    req = urllib.request.Request(
        RESEND_URL, data=dados, method="POST",
        headers={"Authorization": "Bearer " + chave, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        print("[email] boletim enviado:", resp.status, file=sys.stderr)
    return True


def main() -> int:
    if not os.environ.get("RESEND_API_KEY", "").strip() or not os.environ.get("EMAIL_TO", "").strip():
        print("[email] sem RESEND_API_KEY/EMAIL_TO: nada a enviar.", file=sys.stderr)
        return 0
    agora = datetime.now(timezone.utc)
    noticias, erros = recolher(agora)
    candidatos = selecionar(noticias, agora)
    todos = [n for lista in candidatos.values() for n in lista]
    if not todos:
        print("[email] sem notícias: boletim não enviado.", file=sys.stderr)
        return 1
    traduzir_itens(todos)
    por_tema = montar_selecao(agrupar(todos))
    extras = {
        "portfolio": cotacoes_portfolio(),
        "eventos": eventos_proximos(agora, 8),
        "temas": temas_da_semana(noticias, agora),
    }
    corpo = corpo_email(por_tema, agora, noticias, extras)
    assunto = f"Finanças do Dia — semana de {agora.astimezone(LISBOA):%d/%m}"
    enviar(assunto, corpo)
    print(f"[email] feito (fontes com falha: {len(erros)})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
