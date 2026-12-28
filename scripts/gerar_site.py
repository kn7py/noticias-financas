#!/usr/bin/env python3
"""Busca notícias financeiras em feeds RSS públicos e gera a página estática em site/index.html.

Só usa a biblioteca padrão do Python. Corre localmente ou no GitHub Actions.
"""
from __future__ import annotations

import concurrent.futures
import html
import json
import re
import sys
import threading
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

try:
    from zoneinfo import ZoneInfo

    LISBOA = ZoneInfo("Europe/Lisbon")
except Exception:  # sem base de dados de fusos horários: usa UTC
    LISBOA = timezone.utc

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "site" / "index.html"

USER_AGENT = "Mozilla/5.0 (compatible; NoticiasFinancas/1.0; +https://github.com/kn7py/noticias-financas)"

# (nome da fonte, url, idioma, tema por omissão, só finanças?)
FEEDS = [
    ("Jornal de Negócios", "https://www.jornaldenegocios.pt/rss", "pt", "economia", False),
    ("ECO", "https://eco.sapo.pt/feed/", "pt", "economia", False),
    ("InfoMoney", "https://www.infomoney.com.br/feed/", "pt", "economia", True),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "en", "mundo", False),
    ("CNBC Business", "https://www.cnbc.com/id/10001147/device/rss/rss.html", "en", "mundo", False),
    ("CNBC Economy", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664", "en", "mundo", False),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_marketpulse", "en", "mercados", False),
]

# Categorias que indicam opinião, publicidade ou assuntos não financeiros.
CATEGORIAS_EXCLUIDAS = {
    "+m", "brands", "brands’ trabalho", "publicidade", "negócios tv", "opinião", "opiniao",
    "carreira", "política", "pol\u00edtica", "câmara dos deputados", "camara dos deputados",
}

TEMAS = [
    ("mercados", "Mercados"),
    ("empresas", "Empresas"),
    ("economia", "Economia"),
    ("mundo", "Mundo"),
]

# Palavras-chave para classificar cada notícia (sem acentos, minúsculas).
PALAVRAS = {
    "mercados": [
        "bolsa", "bolsas", "mercados", "mercado", "acoes", "psi", "indice", "indices", "stoxx",
        "dax", "cac", "ftse", "wall street", "nasdaq", "dow jones", "s&p", "obrigacoes", "dividendos",
        "cambio", "dolar", "euro", "libra", "iene", "cripto", "bitcoin", "ethereum", "ouro",
        "petroleo", "brent", "commodities", "juros", "yields", "stocks", "stock market", "markets",
        "market", "shares", "currencies", "currency", "oil", "gold", "bitcoin", "crypto",
        "bond yields", "treasury", "wall street", "futures", "rally", "selloff", "ipo", "analise tecnica",
    ],
    "empresas": [
        "empresa", "empresas", "negocios", "resultados", "lucros", "prejuizos", "receitas", "faturacao",
        "fusao", "aquisicao", "compra", "venda", "banca", "banco", "bancos", "seguradora", "energia",
        "telecom", "startup", "startups", "industria", "fabrica", "fabricas", "grupo", "holding",
        "gestao", "ceo", "administracao", "despedimento", "despedimentos", "contratacao", "greve",
        "company", "companies", "earnings", "profit", "revenue", "merger", "acquisition", "takeover",
        "bank", "banks", "airline", "airlines", "retail", "tesla", "apple", "nvidia", "openai",
        "billion", "deal", "stake", "shares", "layoffs", "factory", "business", "firm",
    ],
    "economia": [
        "economia", "economico", "economica", "inflacao", "pib", "crescimento", "recessao", "desemprego",
        "emprego", "salarios", "governo", "orcamento", "impostos", "irs", "iva", "irc", "divida",
        "deficit", "banca central", "banco central", "bce", "fed", "reserva federal", "taxas de juro",
        "comercio", "tarifas", "exportacoes", "importacoes", "prr", "fundos europeus", "habitacao",
        "credito", "precos", "consumo", "poupanca", "pensionistas", "seguranca social",
        "economy", "inflation", "gdp", "recession", "unemployment", "jobs", "payrolls", "wages",
        "central bank", "federal reserve", "ecb", "tax", "taxes", "tariffs", "tariff", "trade",
        "deficit", "debt", "housing", "prices", "consumer", "spending", "interest rates", "rate cut",
        "rate hike", "labour", "labor", "budget", "stimulus", "sanctions", "jobless", "payrolls",
        "consumer credit", "productivity", "unit labor costs", "hiring", "economic",
    ],
}

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_LONGOS = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

LIMITE_RESUMO = 170
JANELA_HORAS = 72
JANELA_FALLBACK_HORAS = 24 * 7
MAX_POR_TEMA = 12
MAX_POR_FONTE = 5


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


PADROES = {
    tema: re.compile(r"\b(?:" + "|".join(re.escape(sem_acentos(p)) for p in palavras) + r")\b")
    for tema, palavras in PALAVRAS.items()
}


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
        if tema is None:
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
        if tema is None:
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
        # Fontes em português primeiro; dentro de cada grupo, mais recentes primeiro.
        dentro.sort(key=lambda n: (0 if n["idioma"] == "pt" else 1, -n["data"].timestamp()))
        # Limita por fonte para o resumo ser variado.
        por_fonte: dict[str, list[dict]] = {}
        escolhidas: list[dict] = []
        for n in dentro:
            if len(por_fonte.get(n["fonte"], [])) >= MAX_POR_FONTE:
                continue
            por_fonte.setdefault(n["fonte"], []).append(n)
            escolhidas.append(n)
            if len(escolhidas) >= MAX_POR_TEMA:
                break
        por_tema[tema] = escolhidas
    return por_tema


def preparar_itens(por_tema: dict[str, list[dict]]) -> None:
    """Traduz para português as notícias em inglês e completa imagens com og:image da página."""
    itens = [n for lista in por_tema.values() for n in lista]

    def trabalho(n: dict) -> None:
        if n["idioma"] != "pt":
            try:
                n["titulo"] = traduzir(n["titulo"])
                if n["resumo"]:
                    n["resumo"] = truncar(traduzir(n["resumo"]))
            except Exception as e:
                print(f"[aviso] tradução falhou para {n['link']}: {e}", file=sys.stderr)
        if not n.get("imagem"):
            n["imagem"] = imagem_da_pagina(n["link"])

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(trabalho, itens))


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


CSS = """
:root{--bg:#f6f6f3;--card:#ffffff;--text:#16181a;--muted:#5d646b;--line:#e3e5e2;--accent:#0b6b4f;--accent-soft:#e6f2ec;--chip:#eef0ed;--shadow:0 1px 2px rgba(0,0,0,.04)}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]){--bg:#0f1214;--card:#171b1e;--text:#e9ecee;--muted:#9aa4ab;--line:#262c30;--accent:#59d19e;--accent-soft:#163027;--chip:#1d2327;--shadow:none}}
:root[data-tema="escuro"]{--bg:#0f1214;--card:#171b1e;--text:#e9ecee;--muted:#9aa4ab;--line:#262c30;--accent:#59d19e;--accent-soft:#163027;--chip:#1d2327;--shadow:none}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:17px;line-height:1.5}
.wrap{max-width:680px;margin:0 auto;padding:0 16px 48px}
header.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:saturate(1.4) blur(10px);-webkit-backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--line)}
.top-in{max-width:680px;margin:0 auto;padding:12px 16px 10px;display:flex;align-items:center;gap:12px}
.brand{flex:1;min-width:0}
.brand h1{margin:0;font-size:1.32rem;line-height:1.15;letter-spacing:-.02em;font-weight:800}
.brand h1 a{color:inherit;text-decoration:none}
.brand h1 span{color:var(--accent)}
.atualizado{margin:2px 0 0;font-size:.8rem;color:var(--muted)}
.atualizado strong{color:var(--text);font-weight:600}
.tema-btn{flex:none;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--text);font-size:1.1rem;cursor:pointer;display:grid;place-items:center;line-height:1}
.tema-btn:active{transform:scale(.95)}
nav.temas{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;max-width:680px;margin:0 auto;scrollbar-width:none}
nav.temas::-webkit-scrollbar{display:none}
nav.temas a{flex:none;padding:6px 13px;border-radius:999px;background:var(--chip);color:var(--text);text-decoration:none;font-size:.86rem;font-weight:600}
main{padding-top:6px}
section.tema{margin-top:22px;scroll-margin-top:92px}
section.tema h2{display:flex;align-items:baseline;gap:8px;margin:0 0 10px;font-size:1.02rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
section.tema h2 small{font-size:.72rem;color:var(--muted);font-weight:600;letter-spacing:0}
article.noticia{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 15px 12px;margin:0 0 10px;box-shadow:var(--shadow)}
article.noticia h3{margin:0 0 5px;font-size:1.08rem;line-height:1.32;letter-spacing:-.01em;font-weight:700}
article.noticia h3 a{color:inherit;text-decoration:none}
article.noticia h3 a:hover,article.noticia h3 a:focus{color:var(--accent);text-decoration:underline;text-underline-offset:2px}
article.noticia figure.foto{margin:0 0 10px;border-radius:10px;overflow:hidden;background:var(--chip);aspect-ratio:16/9}
article.noticia figure.foto img{display:block;width:100%;height:100%;object-fit:cover}
article.noticia p.resumo{margin:0 0 8px;color:var(--muted);font-size:.92rem;line-height:1.45}
article.noticia .meta{margin:0;display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:.78rem;color:var(--muted)}
article.noticia .fonte{background:var(--accent-soft);color:var(--accent);font-weight:700;padding:2px 8px;border-radius:999px}
article.noticia .sep{opacity:.5}
.vazio{color:var(--muted);font-size:.9rem;margin:0 0 10px}
footer.rodape{margin-top:34px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.8rem;line-height:1.55}
footer.rodape p{margin:0 0 6px}
@media (max-width:380px){body{font-size:16px}.brand h1{font-size:1.18rem}}
"""

JS = """
(function(){try{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){document.documentElement.setAttribute('data-tema',t);}}catch(e){}
function icone(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;document.querySelector('.tema-btn').textContent=escuro?'\\u2600\\uFE0E':'\\u263D';document.querySelector('.tema-btn').setAttribute('aria-label',escuro?'Mudar para modo claro':'Mudar para modo escuro');}
window.addEventListener('DOMContentLoaded',function(){icone();document.querySelector('.tema-btn').addEventListener('click',function(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;var novo=escuro?'claro':'escuro';document.documentElement.setAttribute('data-tema',novo);try{localStorage.setItem('tema',novo);}catch(e){}icone();});});})();
"""

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b6b4f'/%3E%3Cpath d='M14 42l10-12 9 7 14-19' fill='none' stroke='%23fff' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"


def gerar_html(por_tema: dict[str, list[dict]], agora: datetime, total: int, falhas: int) -> str:
    nav = "".join(
        f'<a href="#{t}">{rotulo}</a>' for t, rotulo in TEMAS if por_tema.get(t)
    )
    secoes = []
    for tema, rotulo in TEMAS:
        lista = por_tema.get(tema) or []
        if not lista:
            continue
        cartoes = []
        for n in lista:
            resumo = f'<p class="resumo">{esc(n["resumo"])}</p>' if n["resumo"] else ""
            foto = ""
            if n.get("imagem"):
                foto = (
                    '<figure class="foto">'
                    f'<img src="{esc(url_imagem_leve(n["imagem"]))}" data-orig="{esc(n["imagem"])}" '
                    f'alt="{esc(n["titulo"])}" width="680" height="383" loading="lazy" decoding="async" '
                    'referrerpolicy="no-referrer" '
                    "onerror=\"if(!this.dataset.f){this.dataset.f='1';this.src=this.dataset.orig}else{var f=this.closest('figure');if(f)f.remove()}\">"
                    '</figure>'
                )
            cartoes.append(
                '<article class="noticia">'
                f'<h3><a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">{esc(n["titulo"])}</a></h3>'
                f'{foto}'
                f'{resumo}'
                '<p class="meta">'
                f'<span class="fonte">{esc(n["fonte"])}</span>'
                '<span class="sep">·</span>'
                f'<time datetime="{iso_local(n["data"])}">{esc(hora_curta(n["data"], agora))}</time>'
                '</p></article>'
            )
        secoes.append(
            f'<section class="tema" id="{tema}">'
            f'<h2>{rotulo} <small>{len(lista)}</small></h2>'
            + "".join(cartoes)
            + "</section>"
        )

    if not secoes:
        secoes.append('<p class="vazio">Não foi possível carregar notícias nesta atualização. A página será atualizada novamente amanhã.</p>')

    atualizado = esc(data_longa(agora))
    ano = agora.astimezone(LISBOA).year
    nota = ""
    if falhas:
        nota = f"<p>Nesta atualização, {falhas} de {len(FEEDS)} fontes não responderam.</p>"

    return f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b6b4f" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1214" media="(prefers-color-scheme: dark)">
<meta name="description" content="Notícias de mercados, empresas, economia e mundo, atualizadas todos os dias.">
<title>Finanças do Dia — notícias de António</title>
<link rel="icon" href="{FAVICON}">
<script>try{{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){{document.documentElement.setAttribute('data-tema',t);}}}}catch(e){{}}</script>
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <div class="top-in">
    <div class="brand">
      <h1><a href="#topo">Finanças<span>.</span>do Dia</a></h1>
      <p class="atualizado">Atualizado em <strong>{atualizado}</strong> (Lisboa)</p>
    </div>
    <button class="tema-btn" type="button" aria-label="Mudar entre modo claro e escuro">☽</button>
  </div>
</header>
<nav class="temas" aria-label="Temas">{nav}</nav>
<main class="wrap" id="topo">
{''.join(secoes)}
<footer class="rodape">
  <p>{total} notícias de {len(FEEDS)} fontes públicas: Jornal de Negócios, ECO, InfoMoney, BBC Business, CNBC e MarketWatch. Os títulos e resumos das fontes internacionais são traduzidos automaticamente para português e podem ter pequenos erros; toque num título para ler a notícia completa na fonte original.</p>
  {nota}
  <p>Esta página é gerada automaticamente todos os dias de manhã e não tem publicidade nem rastreio.</p>
  <p>© {ano} · Página pessoal de António</p>
</footer>
</main>
<script>{JS}</script>
</body>
</html>
"""


def main() -> int:
    agora = datetime.now(timezone.utc)
    noticias, erros = recolher(agora)
    por_tema = selecionar(noticias, agora)
    total = sum(len(v) for v in por_tema.values())
    if total:
        preparar_itens(por_tema)
    if total == 0:
        print("Sem notícias: nenhuma fonte respondeu ou nenhuma notícia recente foi encontrada. A página anterior fica intacta.", file=sys.stderr)
        return 1
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(gerar_html(por_tema, agora, total, len(erros)), encoding="utf-8")
    print(f"Página gerada: {SAIDA} ({total} notícias; {len(erros)} fontes com falha)", file=sys.stderr)
    for tema, _ in TEMAS:
        print(f"  {tema}: {len(por_tema[tema])}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
