"""Funções de apoio: limpeza de texto, imagens, tradução e datas."""
from __future__ import annotations

import html
import json
import re
import threading
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

from config import LISBOA, LIMITE_RESUMO, MESES, MESES_LONGOS, USER_AGENT

def sem_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def limpar_html(texto: str) -> str:
    texto = re.sub(r"(?is)<(script|style).*?</\1>", " ", texto)
    texto = re.sub(r"(?s)<[^>]+>", " ", texto)
    texto = html.unescape(texto)
    return re.sub(r"\s+", " ", texto).strip()


MRSS = "{http://search.yahoo.com/mrss/}"
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
CONTENT_NS = "{http://purl.org/rss/1.0/modules/content/}"
DIMENSAO_URL = re.compile(r"[/_-](\d{2,3})x(\d{2,3})(?:[^0-9]|$)")


def _dimensao_valida(url: str, largura, altura) -> bool:
    try:
        w = int(largura) if largura else 0
        h = int(altura) if altura else 0
    except (TypeError, ValueError):
        w = h = 0
    if (w and w < 300) or (h and h < 300):
        return False
    m = DIMENSAO_URL.search(url)
    if m and (int(m.group(1)) < 300 or int(m.group(2)) < 300):
        return False
    return True


def imagem_do_item(item: ET.Element) -> str:
    """Imagem do próprio feed: media:content, media:thumbnail, enclosure, itunes ou <img> no conteúdo."""
    candidatos: list[tuple[str, int, int]] = []
    for el in item.iter():
        tag = el.tag
        if tag in (MRSS + "content", MRSS + "thumbnail"):
            url = el.get("url") or ""
            tipo = (el.get("type") or el.get("medium") or "").lower()
            if not url or (tag == MRSS + "content" and tipo and "image" not in tipo):
                continue
            largura, altura = el.get("width") or "", el.get("height") or ""
        elif tag == "enclosure":
            url = el.get("url") or ""
            tipo = (el.get("type") or "").lower()
            if not url or (tipo and not tipo.startswith("image/")):
                continue
            largura, altura = el.get("width") or "", el.get("height") or ""
        elif tag == ITUNES + "image":
            url = el.get("href") or (el.text or "").strip()
            largura = altura = ""
            if not url:
                continue
        else:
            continue
        url = html.unescape(url).strip()
        if not url.startswith("http") or not _dimensao_valida(url, largura, altura):
            continue
        try:
            area = (int(largura) if largura else 0) * (int(altura) if altura else 0)
        except (TypeError, ValueError):
            area = 0
        candidatos.append((url, area, len(candidatos)))
    for tag in ("description", CONTENT_NS + "encoded"):
        bruto = (item.findtext(tag) or "").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
        for m in re.finditer(r'<img\b[^>]*?\bsrc=["\']([^"\']+)["\']', bruto, re.I):
            url = html.unescape(m.group(1)).strip()
            if url.startswith("http") and _dimensao_valida(url, None, None):
                candidatos.append((url, 0, len(candidatos)))
    if not candidatos:
        return ""
    candidatos.sort(key=lambda c: (-c[1], c[2]))
    return candidatos[0][0]


def url_imagem_leve(url: str) -> str:
    """Pede ao weserv.nl (grátis, sem chave) uma versão WebP com 680 px de largura."""
    if url.startswith("http"):
        alvo = url.split("://", 1)[1]
    else:
        alvo = url
    if alvo.startswith("image.cnbcfm.com/"):
        # A CNBC bloqueia intermediários; pedimos-lhe o tamanho certo diretamente.
        partes = urllib.parse.urlsplit(url)
        params = dict(urllib.parse.parse_qsl(partes.query))
        params.update({"w": "680", "h": "383"})
        return urllib.parse.urlunsplit((partes.scheme, partes.netloc, partes.path, urllib.parse.urlencode(params), ""))
    if alvo.startswith("content-media.investing.com/"):
        # O Investing.com bloqueia pedidos diretos; o prefixo ssl: resolve o bloqueio.
        alvo = "ssl:" + alvo
    return "https://images.weserv.nl/?" + urllib.parse.urlencode({"url": alvo, "w": 680, "output": "webp", "q": 70})


def imagem_da_pagina(url: str) -> str:
    """Lê a meta og:image (ou twitter:image) da página da notícia."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            pagina = resp.read(250000).decode("utf-8", "replace")
    except Exception:
        return ""
    for padrao in (
        r'<meta[^>]+(?:property|name)=["\']og:image(?::url)?["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']og:image(?::url)?["\']',
        r'<meta[^>]+(?:property|name)=["\']twitter:image["\'][^>]+content=["\']([^"\']+)',
    ):
        m = re.search(padrao, pagina, re.I)
        if m:
            img = html.unescape(m.group(1)).strip()
            if img.startswith("//"):
                img = "https:" + img
            elif img.startswith("/"):
                img = urllib.parse.urljoin(url, img)
            if img.startswith("http"):
                return img
    return ""


GTX_URL = "https://translate.googleapis.com/translate_a/single"
MYMEMORY_URL = "https://api.mymemory.translated.net/get"
_estado_traducao = {"google_falhas": 0}
_lock_traducao = threading.Lock()


def _obter_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _traduzir_google(texto: str) -> str:
    params = urllib.parse.urlencode({"client": "gtx", "sl": "en", "tl": "pt-PT", "dt": "t", "q": texto})
    dados = _obter_json(GTX_URL + "?" + params)
    partes = [p[0] for p in dados[0] if p and p[0]]
    return html.unescape("".join(partes)).strip()


def _traduzir_mymemory(texto: str) -> str:
    params = urllib.parse.urlencode({"q": texto[:480], "langpair": "en|pt-PT"})
    dados = _obter_json(MYMEMORY_URL + "?" + params)
    if dados.get("responseStatus") != 200:
        return ""
    saida = (dados.get("responseData") or {}).get("translatedText") or ""
    if "MYMEMORY WARNING" in saida.upper():
        return ""
    return html.unescape(saida).strip()


def traduzir(texto: str) -> str:
    """Traduz EN -> PT-PT com o Google Translate público; se falhar, tenta o MyMemory; senão devolve o original."""
    if not texto or not texto.strip():
        return texto
    with _lock_traducao:
        usar_google = _estado_traducao["google_falhas"] < 4
    servicos = [_traduzir_google, _traduzir_mymemory] if usar_google else [_traduzir_mymemory, _traduzir_google]
    for servico in servicos:
        for _ in range(2):
            try:
                saida = servico(texto)
                if servico is _traduzir_google:
                    with _lock_traducao:
                        _estado_traducao["google_falhas"] = 0
                if saida and saida.lower() != texto.lower():
                    return saida
                break
            except Exception:
                if servico is _traduzir_google:
                    with _lock_traducao:
                        _estado_traducao["google_falhas"] += 1
                continue
    return texto


def limpar_resumo(texto: str) -> str:
    texto = limpar_html(texto)
    # Remove restos típicos de feeds WordPress e chamadas de rodapé.
    texto = re.sub(
        r"(?is)\s*(the post|o post|o artigo)\s+.{0,120}?\s+(appeared first on|apareceu primeiro em).*$",
        "",
        texto,
    )
    texto = re.sub(r"(?is)\s*(leia (mais|também|tambem)|saiba mais|read more|continue reading).*$", "", texto)
    texto = re.sub(r"(?is)\s*(artigo tem mais de|conteúdo reservado|conteudo reservado).*$", "", texto)
    return texto.strip(" -–—|•·")


def truncar(texto: str, limite: int = LIMITE_RESUMO) -> str:
    if len(texto) <= limite:
        return texto
    corte = texto[:limite].rsplit(" ", 1)[0].rstrip(" ,.;:-–—")
    return corte + "…"

def hora_curta(dt: datetime, agora: datetime) -> str:
    local = dt.astimezone(LISBOA)
    hoje = agora.astimezone(LISBOA).date()
    dia = local.date()
    if dia == hoje:
        return f"Hoje, {local:%H:%M}"
    if dia == hoje - timedelta(days=1):
        return f"Ontem, {local:%H:%M}"
    return f"{local.day} {MESES[local.month - 1]}, {local:%H:%M}"


def data_longa(dt: datetime) -> str:
    local = dt.astimezone(LISBOA)
    return f"{local.day} de {MESES_LONGOS[local.month - 1]} de {local.year}, às {local:%H:%M}"


def iso_local(dt: datetime) -> str:
    return dt.astimezone(LISBOA).isoformat(timespec="minutes")


def esc(texto: str) -> str:
    return html.escape(texto, quote=True)


def cotacoes_wall_street() -> list[dict]:
    """Últimos fechos dos três índices de Wall Street (Yahoo Finance, sem chave)."""
    saida: list[dict] = []
    for nome, simbolo in (("S&P 500", "^GSPC"), ("Nasdaq", "^IXIC"), ("Dow Jones", "^DJI")):
        try:
            url = (
                "https://query1.finance.yahoo.com/v8/finance/chart/"
                + urllib.parse.quote(simbolo) + "?range=5d&interval=1d"
            )
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=12) as resp:
                dados = json.loads(resp.read().decode("utf-8", "replace"))
            serie = dados["chart"]["result"][0]
            fechos = serie["indicators"]["quote"][0]["close"]
            pares = [(m, f) for m, f in zip(serie["timestamp"], fechos) if f is not None]
            if len(pares) < 2:
                continue
            marca, fecho = pares[-1]
            anterior = pares[-2][1]
            if not anterior:
                continue
            saida.append({
                "nome": nome,
                "valor": fecho,
                "variacao": (fecho - anterior) / anterior * 100,
                "data": datetime.fromtimestamp(marca, tz=timezone.utc),
            })
        except Exception:
            continue
    return saida