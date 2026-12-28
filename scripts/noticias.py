"""Leitura dos feeds, classificação por tema, tradução, agrupamento e seleção."""
from __future__ import annotations

import concurrent.futures
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from config import (
    CANDIDATOS_POR_FONTE, CANDIDATOS_POR_TEMA, CATEGORIAS_EXCLUIDAS, FEEDS,
    JANELA_FALLBACK_HORAS, JANELA_HORAS, MAX_POR_FONTE, MAX_POR_FONTE_SECUNDARIA, MAX_POR_TEMA,
    MAX_SECUNDARIAS_POR_TEMA, TEMAS, USER_AGENT,
)
from filtros import PADROES, STOPWORDS, e_dos_eua, e_ruido
from setores import setores_do_item
from util import (
    imagem_da_pagina, imagem_do_item, limpar_html, limpar_resumo, sem_acentos, traduzir, truncar,
)

def classificar(titulo: str, categoria: str, resumo: str, idioma: str, tema_por_omissao: str, so_financas: bool):
    alvo = sem_acentos(f"{categoria} {titulo} {resumo[:200]}")
    cat = sem_acentos(categoria)
    # Categorias explícitas primeiro.
    if re.search(r"\b(bolsa|mercados|mercado|analise tecnica|dividendos)\b", cat):
        return "mercados"
    if re.search(r"\b(empresas|banca|bancos|construcao|automoveis)\b", cat):
        return "empresas"
    if re.search(r"\b(economia|macro|fundos (europeus|comunitarios)|prr|financas publicas)\b", cat):
        return "economia"
    if re.search(r"\b(internacional|mundo|americas|europa|asia)\b", cat):
        return "mundo"

    for tema, padrao in PADROES.items():
        if padrao.search(alvo):
            return tema

    if so_financas:
        return None
    return tema_por_omissao


def descarregar(url: str) -> bytes:
    ultimo_erro: Exception | None = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read()
        except Exception as e:  # rede instável: tenta uma vez mais
            ultimo_erro = e
    raise RuntimeError(f"falha ao descarregar {url}: {ultimo_erro}")


def data_publicacao(item: ET.Element) -> datetime | None:
    for tag in ("pubDate", "date", "{http://purl.org/dc/elements/1.1/}date"):
        valor = item.findtext(tag)
        if valor:
            try:
                dt = parsedate_to_datetime(valor.strip())
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass
            try:  # alguns feeds usam "2026-12-28 22:42:55" (sem fuso horário)
                dt = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass
    for tag in ("{http://www.w3.org/2005/Atom}updated", "{http://www.w3.org/2005/Atom}published"):
        valor = item.findtext(tag)
        if valor:
            try:
                dt = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass
    return None


def ler_feed(config) -> list[dict]:
    nome, url, idioma, tema_omissao, so_financas = config
    bruto = descarregar(url)
    root = ET.fromstring(bruto)
    itens = root.findall(".//item")
    if not itens:
        # feed Atom
        ns = {"a": "http://www.w3.org/2005/Atom"}
        itens = root.findall(".//a:entry", ns)
        if itens:
            return ler_feed_atom(nome, itens, idioma, tema_omissao, so_financas)
    noticias = []
    for item in itens:
        titulo = limpar_html(item.findtext("title") or "")
        link = (item.findtext("link") or "").strip()
        if not titulo or not link.startswith("http"):
            continue
        data = data_publicacao(item)
        if data is None:
            continue
        categorias = [c.text.strip() for c in item.findall("category") if c.text]
        if any(sem_acentos(c) in CATEGORIAS_EXCLUIDAS for c in categorias):
            continue
        categoria = ", ".join(categorias)
        resumo = limpar_resumo(item.findtext("description") or "")
        if not resumo:
            resumo = limpar_resumo(item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or "")
        tema = classificar(titulo, categoria, resumo, idioma, tema_omissao, so_financas)
        if tema is None or e_ruido(titulo, categoria, resumo):
            continue
        noticias.append({
            "titulo": titulo,
            "link": link,
            "resumo": truncar(resumo),
            "fonte": nome,
            "idioma": idioma,
            "tema": tema,
            "data": data,
            "imagem": imagem_do_item(item),
        })
    return noticias


def ler_feed_atom(nome, itens, idioma, tema_omissao, so_financas):
    noticias = []
    for item in itens:
        titulo = limpar_html(item.findtext("{http://www.w3.org/2005/Atom}title") or "")
        link = ""
        for l in item.findall("{http://www.w3.org/2005/Atom}link"):
            if l.get("rel", "alternate") == "alternate" and l.get("href"):
                link = l.get("href")
                break
        if not titulo or not link.startswith("http"):
            continue
        data = data_publicacao(item)
        if data is None:
            continue
        resumo = limpar_resumo(item.findtext("{http://www.w3.org/2005/Atom}summary") or "")
        tema = classificar(titulo, "", resumo, idioma, tema_omissao, so_financas)
        if tema is None or e_ruido(titulo, "", resumo):
            continue
        noticias.append({
            "titulo": titulo, "link": link, "resumo": truncar(resumo),
            "fonte": nome, "idioma": idioma, "tema": tema, "data": data,
            "imagem": imagem_do_item(item),
        })
    return noticias


def chave_dedup(titulo: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", sem_acentos(titulo))[:70]


def recolher(agora: datetime):
    noticias: list[dict] = []
    erros: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(FEEDS)) as pool:
        futuros = {pool.submit(ler_feed, f): f[0] for f in FEEDS}
        for fut in concurrent.futures.as_completed(futuros):
            nome = futuros[fut]
            try:
                lista = fut.result()
                noticias.extend(lista)
                print(f"[ok] {nome}: {len(lista)} notícias", file=sys.stderr)
            except Exception as e:
                erros.append(f"{nome}: {e}")
                print(f"[erro] {nome}: {e}", file=sys.stderr)
    return noticias, erros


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


def traduzir_itens(itens: list[dict]) -> None:
    """Traduz para português o título e o resumo das notícias em inglês."""
    def trabalho(n: dict) -> None:
        if n["idioma"] == "pt":
            return
        try:
            n["titulo"] = traduzir(n["titulo"])
            if n["resumo"]:
                n["resumo"] = truncar(traduzir(n["resumo"]))
        except Exception as e:
            print(f"[aviso] tradução falhou para {n['link']}: {e}", file=sys.stderr)
        # Volta a testar o ruído depois da tradução (ex.: "Artigo de opinião", "O meu irmão...").
        if e_ruido(n["titulo"], "", n.get("resumo", "")):
            n["_ruido"] = True

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(trabalho, itens))


def _tokens(texto: str) -> set[str]:
    return {
        p for p in re.findall(r"[a-z0-9]+", sem_acentos(texto))
        if len(p) >= 3 and p not in STOPWORDS and not p.isdigit()
    }


def _mesma_historia(a: dict, b: dict) -> bool:
    ta, tb = a["_tokens"], b["_tokens"]
    if not ta or not tb:
        return False
    comuns = len(ta & tb)
    if comuns < 2:
        return False
    semelhanca = comuns / min(len(ta), len(tb))
    return semelhanca >= 0.42


def agrupar(itens: list[dict]) -> list[list[dict]]:
    """Junta notícias de fontes diferentes que contam a mesma história."""
    itens = [n for n in itens if not n.get("_ruido")]
    for n in itens:
        n["_tokens"] = _tokens(n["titulo"])
    ordenados = sorted(itens, key=lambda n: (0 if n["idioma"] == "pt" else 1, -n["data"].timestamp()))
    grupos: list[list[dict]] = []
    for n in ordenados:
        juntou = False
        for grupo in grupos:
            if any(_mesma_historia(n, membro) for membro in grupo):
                grupo.append(n)
                juntou = True
                break
        if not juntou:
            grupos.append([n])
    return grupos


def montar_selecao(grupos: list[list[dict]]) -> dict[str, list[dict]]:
    """Escolhe um cartão por história, com prioridade ao mercado dos EUA e limite por fonte."""
    por_tema: dict[str, list[dict]] = {t: [] for t, _ in TEMAS}
    por_fonte: dict[str, dict[str, int]] = {t: {} for t, _ in TEMAS}
    secundarias: dict[str, int] = {t: 0 for t, _ in TEMAS}
    preparados: list[tuple[bool, dict]] = []
    for grupo in grupos:
        # Representante: em português, com imagem, mais recente.
        rep = sorted(
            grupo,
            key=lambda m: (0 if m["idioma"] == "pt" else 1, 0 if m.get("imagem") else 1, -m["data"].timestamp()),
        )[0]
        dos_eua = any(e_dos_eua(m["fonte"], m["titulo"], m.get("resumo", "")) for m in grupo)
        if not rep.get("imagem"):
            rep["imagem"] = next((m["imagem"] for m in grupo if m.get("imagem")), "")
        outras: list[tuple[str, str]] = []
        vistas = {rep["fonte"]}
        for m in sorted(grupo, key=lambda m: (0 if m["idioma"] == "pt" else 1, -m["data"].timestamp())):
            if m is rep or m["fonte"] in vistas:
                continue
            vistas.add(m["fonte"])
            outras.append((m["fonte"], m["link"]))
        rep["outras"] = outras[:4]
        rep["eua"] = dos_eua
        rep["setores"] = setores_do_item(rep["titulo"], rep.get("resumo", ""))
        preparados.append((dos_eua, rep))
    # EUA primeiro; fontes locais só preenchem o resto, com limite.
    preparados.sort(key=lambda c: (
        0 if c[0] else 1,
        0 if c[1]["idioma"] == "pt" else 1,
        0 if c[1].get("imagem") else 1,
        -c[1]["data"].timestamp(),
    ))
    for dos_eua, rep in preparados:
        tema = rep["tema"]
        if len(por_tema[tema]) >= MAX_POR_TEMA:
            continue
        limite = MAX_POR_FONTE if dos_eua else MAX_POR_FONTE_SECUNDARIA
        if por_fonte[tema].get(rep["fonte"], 0) >= limite:
            continue
        if not dos_eua and secundarias[tema] >= MAX_SECUNDARIAS_POR_TEMA:
            continue
        if not dos_eua:
            secundarias[tema] += 1
        por_fonte[tema][rep["fonte"]] = por_fonte[tema].get(rep["fonte"], 0) + 1
        por_tema[tema].append(rep)
    return por_tema


def preparar_imagens(por_tema: dict[str, list[dict]]) -> None:
    """Completa com og:image da página as notícias que não trouxeram imagem do feed."""
    itens = [n for lista in por_tema.values() for n in lista]

    def trabalho(n: dict) -> None:
        if not n.get("imagem"):
            n["imagem"] = imagem_da_pagina(n["link"])

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(trabalho, itens))
