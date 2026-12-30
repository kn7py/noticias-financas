"""Leitura da página pública de notícias do AS Club (título, data, imagem e ligação)."""
from __future__ import annotations

import html
import re
import time
import urllib.request
from datetime import datetime, timezone

from config import AS_CLUB_URL, USER_AGENT
from filtros import e_ruido
from util import limpar_html

AS_CLUB_BASE = "https://www.asclub.pt/noticias/"
AS_CLUB_ARTIGO = re.compile(r'<a[^>]*href="\./noticias/([^"]+)"[^>]*>(.*?)</a>', re.S)
LIMITE_BYTES = 10 * 1024 * 1024  # a página tem ~4 MB; corta se crescer demasiado
TENTATIVAS = 2


def _descarregar(url: str) -> bytes:
    """Descarrega a página com limite de tamanho e uma nova tentativa em caso de falha."""
    ultimo_erro: Exception | None = None
    for tentativa in range(TENTATIVAS):
        if tentativa:
            time.sleep(1.5)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                partes: list[bytes] = []
                total = 0
                while total < LIMITE_BYTES:
                    bloco = resp.read(65536)
                    if not bloco:
                        break
                    partes.append(bloco)
                    total += len(bloco)
                if not partes:
                    raise RuntimeError("resposta vazia")
                return b"".join(partes)
        except Exception as e:  # rede instável: tenta uma vez mais
            ultimo_erro = e
    raise RuntimeError(f"falha ao descarregar {url}: {ultimo_erro}")


def ler_asclub(nome: str, idioma: str, tema_omissao: str, so_financas: bool, classificar) -> list[dict]:
    """Lê a lista pública de notícias do AS Club (sem RSS). Em falha, levanta erro e as outras fontes continuam."""
    pagina = _descarregar(AS_CLUB_URL).decode("utf-8", "replace")
    achados = AS_CLUB_ARTIGO.findall(pagina)
    if not achados:
        raise RuntimeError("AS Club: página sem artigos reconhecíveis (o layout pode ter mudado)")
    noticias = []
    vistos: set[str] = set()
    for slug, dentro in achados:
        if slug in vistos:
            continue
        vistos.add(slug)
        data_txt = re.search(r'<time[^>]*datetime="([^"]+)"', dentro)
        titulo_txt = re.search(r'<h3[^>]*>(.*?)</h3>', dentro, re.S)
        if not data_txt or not titulo_txt:
            continue
        titulo = limpar_html(titulo_txt.group(1))
        if not titulo:
            continue
        try:
            data = datetime.fromisoformat(data_txt.group(1).strip().replace("Z", "+00:00"))
            if data.tzinfo is None:
                data = data.replace(tzinfo=timezone.utc)
            data = data.astimezone(timezone.utc)
        except ValueError:
            continue
        img = re.search(r'<img[^>]*\bsrc="([^"]+)"', dentro)
        imagem = html.unescape(img.group(1)).strip() if img else ""
        if not imagem.startswith("http"):
            imagem = ""
        tema = classificar(titulo, "", "", idioma, tema_omissao, so_financas)
        if tema is None or e_ruido(titulo, "", ""):
            continue
        noticias.append({
            "titulo": titulo,
            "link": AS_CLUB_BASE + slug,
            "resumo": "",
            "fonte": nome,
            "idioma": idioma,
            "tema": tema,
            "data": data,
            "imagem": imagem,
        })
    return noticias
