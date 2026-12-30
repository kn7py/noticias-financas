#!/usr/bin/env python3
"""Busca notícias financeiras em feeds RSS públicos e gera a página estática em site/index.html.

Só usa a biblioteca padrão do Python. Corre localmente ou no GitHub Actions.
Os restantes módulos estão nesta mesma pasta: config, filtros, util, noticias e pagina.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

from calendario import eventos_proximos
from config import SAIDA, TEMAS
from dividendos import descarregar_logos
from noticias import agrupar, montar_selecao, preparar_imagens, recolher, selecionar, traduzir_itens
from pagina import gerar_html
from portfolio import cotacoes_portfolio
from pwa import escrever_pwa
from semana import fecho_semanal, temas_da_semana
from util import cotacoes_wall_street

def main() -> int:
    agora = datetime.now(timezone.utc)
    noticias, erros = recolher(agora)
    candidatos = selecionar(noticias, agora)
    if not any(candidatos.values()):
        print("Sem notícias: nenhuma fonte respondeu ou nenhuma notícia recente foi encontrada. A página anterior fica intacta.", file=sys.stderr)
        return 1
    todos = [n for lista in candidatos.values() for n in lista]
    traduzir_itens(todos)
    grupos = agrupar(todos)
    por_tema = montar_selecao(grupos)
    total = sum(len(v) for v in por_tema.values())
    preparar_imagens(por_tema)
    if total == 0:
        print("Sem notícias: nenhuma fonte respondeu ou nenhuma notícia recente foi encontrada. A página anterior fica intacta.", file=sys.stderr)
        return 1
    fecho = cotacoes_wall_street()
    extras = {
        "portfolio": cotacoes_portfolio(),
        "eventos": eventos_proximos(agora),
        "temas": temas_da_semana(noticias, agora),
        "fecho_semanal": fecho_semanal(),
        "logos": descarregar_logos(SAIDA.parent / "logos"),
    }
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(gerar_html(por_tema, agora, total, len(erros), fecho, extras), encoding="utf-8")
    escrever_pwa(SAIDA.parent, agora)
    print(f"Página gerada: {SAIDA} ({total} notícias; {len(erros)} fontes com falha; {len(fecho)} índices)", file=sys.stderr)
    for tema, _ in TEMAS:
        print(f"  {tema}: {len(por_tema[tema])}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
