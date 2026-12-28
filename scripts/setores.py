"""Etiquetas de setor para os cartões (palavras sem acentos; a ordem dá prioridade)."""
from __future__ import annotations

import re

from util import sem_acentos

SETORES = {
    "Fed & Juros": [
        "fed", "reserva federal", "fomc", "powell", "taxas de juro", "taxa de juro", "juros",
        "yields", "treasury", "tesouro", "obrigacoes", "bce", "banco central", "inflacao", "cpi",
        "pce", "payrolls", "desemprego", "emprego", "divida publica", "deficit",
    ],
    "Cripto": [
        "bitcoin", "ethereum", "cripto", "criptomoeda", "criptomoedas", "crypto", "blockchain",
        "stablecoin", "stablecoins", "binance", "coinbase", "solana", "xrp", "dogecoin", "nft", "nfts",
    ],
    "Tecnologia": [
        "tecnologia", "tecnologicas", "tech", "chips", "semicondutores", "inteligencia artificial",
        "openai", "nvidia", "apple", "microsoft", "alphabet", "google", "amazon", "software",
        "cloud", "nuvem", "intel", "amd", "qualcomm", "tsmc", "samsung", "oracle", "palantir",
        "ionq", "broadcom", "uber", "airbnb",
    ],
    "Energia": [
        "petroleo", "brent", "wti", "gas natural", "opep", "energia", "energetica", "exxon",
        "chevron", "shell", "refinaria", "refinarias", "eletricidade", "renovaveis", "solar",
        "eolica", "uranio", "nuclear",
    ],
    "Bancos": [
        "bancos", "banco", "banca", "jpmorgan", "goldman", "morgan stanley", "citigroup",
        "wells fargo", "bank of america", "berkshire", "credito", "emprestimo", "emprestimos",
        "seguradora", "seguradoras", "seguros",
    ],
    "Automóvel": [
        "tesla", "automoveis", "automovel", "automotiva", "carros", "carro", "veiculos", "ford",
        "general motors", "toyota", "volkswagen", "bmw", "mercedes", "stellantis", "eletricos",
    ],
    "Saúde": [
        "saude", "farmaceutica", "farmaceuticas", "farmacia", "pfizer", "moderna", "eli lilly",
        "lilly", "johnson & johnson", "novartis", "biotech", "medicamentos", "vacina", "vacinas",
        "merck", "abbvie",
    ],
    "Defesa": [
        "defesa", "defense", "pentagono", "lockheed", "raytheon", "northrop", "rtx", "boeing",
        "airbus", "misseis",
    ],
    "Consumo & Retalho": [
        "retalho", "retail", "walmart", "target", "costco", "home depot", "consumidor",
        "consumidores", "consumo", "vendas a retalho", "nike", "mcdonald", "starbucks", "pepsi",
        "coca-cola", "procter", "netflix",
    ],
    "Imobiliário": [
        "imobiliario", "imobiliarias", "habitacao", "imoveis", "imovel", "hipoteca", "hipotecas",
        "mortgage", "casas", "construcao", "homebuilders", "reits", "arrendamento", "rendas",
    ],
}
PADROES_SETOR = {
    rotulo: re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(palavras, key=len, reverse=True)) + r")\b")
    for rotulo, palavras in SETORES.items()
}


def setores_do_item(titulo: str, resumo: str) -> list[str]:
    """Devolve até duas etiquetas de setor para o título e o resumo (já em português)."""
    alvo = sem_acentos(f"{titulo} {resumo[:200]}")
    return [rotulo for rotulo, padrao in PADROES_SETOR.items() if padrao.search(alvo)][:2]
