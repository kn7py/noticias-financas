"""Glossário do mercado: termos explicados num toque, dentro dos cartões."""
from __future__ import annotations

import html
import json
import re

from util import sem_acentos

# termo (como aparece) -> explicação curta (PT-PT)
TERMOS = {
    "yield": "Rendimento anual de um investimento em % do preço. Muito usado para obrigações e dividendos.",
    "guidance": "Previsão da própria empresa para os próximos resultados. Se baixar, as ações costumam cair.",
    "lock-up": "Período em que os acionistas grandes (ou trabalhadores) não podem vender as ações.",
    "sell-off": "Vaga de vendas: muitos investidores vendem ao mesmo tempo e o preço cai.",
    "rally": "Subida forte e rápida dos preços.",
    "IPO": "Oferta pública inicial: a primeira vez que uma empresa vende ações na bolsa.",
    "ex-dividendo": "Primeiro dia em que comprar a ação já não dá direito ao próximo dividendo.",
    "dividendos": "Parte do lucro que a empresa paga aos acionistas, normalmente por trimestre.",
    "dividendo": "Parte do lucro que a empresa paga aos acionistas, normalmente por trimestre.",
    "consenso": "Média das previsões dos analistas para os resultados ou para o preço da ação.",
    "spread": "Diferença entre o preço de compra e o de venda, ou entre dois juros.",
    "volatilidade": "O quanto o preço sobe e desce em pouco tempo. Mais volatilidade é mais risco.",
    "recompra": "A empresa compra as suas próprias ações, o que costuma ajudar o preço.",
    "Fed": "Banco central dos Estados Unidos. Decide as taxas de juro que mexem com todo o mercado.",
    "FOMC": "Comité da Fed que decide as taxas de juro dos Estados Unidos.",
    "tarifas": "Impostos sobre produtos importados. Podem subir preços e reduzir o comércio.",
    "tarifa": "Imposto sobre produtos importados. Pode subir preços e reduzir o comércio.",
    "juros": "Custo do dinheiro. Quando os juros sobem, as empresas e as bolsas costumam sofrer.",
    "inflação": "Subida geral dos preços. Faz o dinheiro valer menos e pesa nas decisões dos bancos centrais.",
    "PIB": "Produto Interno Bruto: o valor de tudo o que um país produz. Mede o crescimento da economia.",
    "lucro": "O que a empresa ganha depois de pagar todos os custos.",
    "lucros": "O que a empresa ganha depois de pagar todos os custos.",
    "receita": "O dinheiro que a empresa entra com as vendas, antes de descontar custos.",
    "receitas": "O dinheiro que a empresa entra com as vendas, antes de descontar custos.",
    "balanço": "Retrato das contas da empresa: o que tem, o que deve e o que ganhou.",
    "trimestre": "Período de três meses. As empresas apresentam resultados uma vez por trimestre.",
}
_MAPA = {sem_acentos(t): t for t in TERMOS}
_PADRAO = re.compile(
    r"(?<![a-z0-9])(" + "|".join(re.escape(sem_acentos(t)) for t in sorted(TERMOS, key=len, reverse=True)) + r")(?![a-z0-9])",
    re.I,
)
CLASSE = "termo"


def marcar(texto: str) -> str:
    """Escapa o texto e transforma os termos do glossário em botões que mostram a explicação."""
    if not texto:
        return ""
    alvo = sem_acentos(texto)
    partes = []
    pos = 0
    for m in _PADRAO.finditer(alvo):
        chave = _MAPA.get(m.group(1).lower())
        if not chave:
            continue
        partes.append(html.escape(texto[pos:m.start()], quote=True))
        partes.append(
            f'<button class="{CLASSE}" type="button" data-termo="{html.escape(chave, quote=True)}">'
            f'{html.escape(texto[m.start():m.end()])}</button>'
        )
        pos = m.end()
    partes.append(html.escape(texto[pos:], quote=True))
    return "".join(partes)


def dados_html() -> str:
    """JSON com as explicações, lido pelo JavaScript da página."""
    return '<script id="glossario-dados" type="application/json">' + json.dumps(TERMOS, ensure_ascii=False) + '</script>'


def sheet_html() -> str:
    return (
        '<div id="termo-sheet" class="termo-sheet" hidden role="dialog" aria-live="polite">'
        '<button type="button" class="termo-fechar" aria-label="Fechar">×</button>'
        '<strong id="termo-titulo"></strong><p id="termo-texto"></p></div>'
    )


def glossario_html() -> str:
    itens = "".join(f"<dt>{html.escape(t)}</dt><dd>{html.escape(d)}</dd>" for t, d in TERMOS.items())
    return (
        '<details class="glossario"><summary>Glossário do mercado</summary>'
        '<p class="gloss-dica">Nos resumos, as palavras sublinhadas têm explicação: toque nelas.</p>'
        f'<dl>{itens}</dl></details>'
    )
