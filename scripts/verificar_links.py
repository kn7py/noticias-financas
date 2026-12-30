#!/usr/bin/env python3
"""Verifica ligações e imagens do site publicado e mostra um relatório simples no log."""
from __future__ import annotations

import concurrent.futures
import html
import re
import sys
import time
import urllib.request

from config import SITE_URL, USER_AGENT

LIMITE = 10
BLOQUEIO = {401, 403, 429}


def _abrir(url: str) -> int:
    """Devolve o código HTTP (0 se falhar). Tenta HEAD e, se recusado, GET."""
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=metodo, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=LIMITE) as resp:
                return resp.status
        except Exception as e:
            codigo = getattr(e, "code", 0)
            if metodo == "HEAD" and codigo in (403, 405, 429, 0):
                continue
            return codigo or 0
    return 0


def main() -> int:
    url = SITE_URL + "?t=" + str(int(time.time()))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=20) as resp:
            pagina = resp.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"[links] não foi possível ler o site: {e}", file=sys.stderr)
        return 0
    noticias = {html.unescape(u) for u in re.findall(r'<h3><a href="(https?://[^"]+)"', pagina)}
    imagens = {html.unescape(u) for u in re.findall(r'data-orig="(https?://[^"]+)"', pagina)}
    alvos = sorted(noticias) + sorted(imagens)
    if not alvos:
        print("[links] nenhuma ligação encontrada na página.", file=sys.stderr)
        return 0
    falhas: list[tuple[str, int]] = []
    bloqueados: list[tuple[str, int]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        resultados = list(pool.map(lambda u: (u, _abrir(u)), alvos))
    for u, codigo in resultados:
        if 200 <= codigo < 400:
            continue
        if codigo in BLOQUEIO:
            bloqueados.append((u, codigo))
        else:
            falhas.append((u, codigo))
    print(
        f"[links] {len(resultados)} ligações/imagens: {len(resultados) - len(falhas) - len(bloqueados)} ok, "
        f"{len(bloqueados)} bloqueadas a robôs, {len(falhas)} com falha",
        file=sys.stderr,
    )
    for u, codigo in falhas[:40]:
        print(f"[links] FALHA {codigo}: {u}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
