"""Filtro de assuntos fora de finanças: política, entretenimento, desporto, casos sociais."""
from __future__ import annotations

import re

from config import FONTES_EUA, PALAVRAS
from ruido import PADRAO_MERCADO, PADRAO_RUIDO
from util import sem_acentos

FINANCEIRAS = {p for palavras in PALAVRAS.values() for p in palavras} | {
    "acao", "acoes", "banco", "bancos", "banca", "bolsa", "bolsas", "cambio", "capital", "chips",
    "chip", "comercio", "commodities", "contas", "cotacao", "cotacoes", "credito", "cripto",
    "criptomoeda", "deficit", "divida", "dividendo", "dividendos", "dolar", "economia", "economico",
    "economica", "emprestimo", "emprestimos", "empresa", "empresas", "energia", "euro", "exportacoes",
    "fabrica", "fabricas", "falencia", "fed", "fundo", "fundos", "fusao", "habitacao", "hipoteca",
    "importacoes", "imposto", "impostos", "indice", "indices", "industria", "inflacao", "investidor",
    "investidores", "investimento", "investimentos", "ipo", "juro", "juros", "libra", "lucro", "lucros",
    "mercado", "mercados", "moeda", "moedas", "nasdaq", "negocio", "negocios", "obrigacoes", "orcamento",
    "ouro", "petroleo", "pib", "poupanca", "preco", "precos", "prejuizo", "prejuizos", "psi", "receita",
    "receitas", "renda", "resultado", "resultados", "salario", "salarios", "seguro", "seguros",
    "startup", "startups", "tarifa", "tarifas", "taxa", "taxas", "tesouro", "venda", "vendas",
    "wall street", "bce", "reserva federal", "banco central", "taxas de juro", "mercado de trabalho",
    "bonds", "budget", "business", "deal", "debt", "earnings", "equity", "forex", "funds", "futures",
    "gold", "housing", "inflation", "investors", "jobs", "layoffs", "market", "markets", "merger",
    "oil", "prices", "profit", "rally", "revenue", "sales", "selloff", "shares", "stake", "stock",
    "stocks", "tariffs", "trade", "unemployment", "wages", "yields", "acquisition", "factory", "fed",
    "borrows", "borrowed", "borrowing", "surplus", "surpluses", "pension", "pensions", "pensioner",
    "pensioners", "mortgage", "mortgages", "lender", "lenders", "insurer", "insurers", "insurance",
    "loan", "loans", "cost", "costs", "income", "salary", "salaries", "investor", "investment",
    "investments", "exports", "export", "imports", "import", "manufacturing", "output", "growth",
    "slowdown", "rates", "energy", "cash", "price", "valuation", "taxpayer", "taxpayers", "automaker",
    "automakers", "carmaker", "carmakers", "car makers", "defence", "defense", "aviation",
}

# Categorias que indicam claramente entretenimento, desporto ou sociedade.
CATEGORIAS_RUIDO = re.compile(
    r"\b(entretenimento|celebridades|cinema|musica|televisao|cultura|desporto|esportes|esporte|futebol|"
    r"sociedade|justica|policia|saude|estilo de vida|lifestyle|gastronomia|moda)\b"
)

# Palavras sem valor para agrupar notícias (sem acentos).
STOPWORDS = {
    "para", "pelo", "pela", "pelos", "pelas", "com", "sem", "entre", "sobre", "apos", "ante", "ate",
    "dos", "das", "nos", "nas", "num", "numa", "uma", "uns", "umas", "que", "como", "mas", "mais",
    "menos", "muito", "muita", "esta", "estao", "este", "estes", "estas", "isso", "isto", "aquilo",
    "sao", "sera", "foram", "foi", "tem", "ter", "tinha", "havia", "pode", "vao", "vai", "depois",
    "antes", "durante", "contra", "desde", "onde", "quando", "qual", "quais", "cujo", "cuja", "seu",
    "sua", "seus", "suas", "nosso", "nossa", "ele", "ela", "eles", "elas", "voce", "voces",
    "tambem", "ainda", "apenas", "nao", "sem", "the", "and", "for", "with", "that", "this", "from",
    "after", "before", "over", "into", "about", "amid", "will", "are", "was", "were", "has", "have",
    "had", "its", "their", "they", "them", "than", "then", "but", "not", "more", "less", "new",
    "says", "said", "could", "would", "should", "may", "might", "out", "off", "via", "year", "years",
    "por", "ano", "anos", "novo", "nova", "novos", "novas", "aos", "sua", "suas", "seu", "seus", "era",
}

PADROES = {
    tema: re.compile(r"\b(?:" + "|".join(re.escape(sem_acentos(p)) for p in palavras) + r")\b")
    for tema, palavras in PALAVRAS.items()
}

FINANCEIRAS.discard("governo")
# "ação" também aparece em "ação militar": só conta como finanças com outra palavra de mercado.
FINANCEIRAS_FORTES = FINANCEIRAS - {"acao", "acoes"}
PADRAO_FORTE = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(FINANCEIRAS_FORTES, key=len, reverse=True)) + r")\b")

# Palavras que mostram ligação ao mercado dos EUA.
EUA = {
    "wall street", "wall st", "s&p 500", "s&p", "nasdaq", "nyse", "fed", "federal reserve",
    "reserva federal", "fomc", "powell", "treasury", "yields", "tesouro", "eua", "estados unidos",
    "u.s.", "america", "american", "trump", "tarifas", "tariffs", "dolar", "dollar", "nvidia", "apple",
    "tesla", "microsoft", "alphabet", "google", "amazon", "meta", "openai", "bitcoin", "cripto",
    "crypto", "oil", "petroleo", "brent", "gold", "ouro", "cpi", "pce", "payrolls", "earnings", "ipo",
    "bonds", "obrigacoes", "stocks", "acoes", "shares", "sec", "silicon valley", "etf", "fundos",
    "10-year", "2-year", "yield", "indices", "index", "bank of america", "jpmorgan", "goldman sachs",
    "morgan stanley", "citigroup", "wells fargo", "berkshire", "boeing", "intel", "amd", "qualcomm",
    "dolares", "semicondutores", "semicondutor", "chips", "semiconductors", "spacex", "anthropic",
    "salesforce", "exxon", "chevron", "robinhood", "vistra", "nebius", "palantir", "oracle",
    "broadcom", "ciberseguranca", "gnl", "mcdonald", "mcdonalds", "realty income", "vici",
    "home depot", "homedepot", "pepsico", "pepsi",
}
PADRAO_EUA = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(EUA, key=len, reverse=True)) + r")\b")


def e_dos_eua(fonte: str, titulo: str, resumo: str) -> bool:
    """Verdadeiro para notícias de fontes dos EUA ou sobre o mercado americano."""
    if fonte in FONTES_EUA:
        return True
    return bool(PADRAO_EUA.search(sem_acentos(f"{titulo} {resumo[:250]}")))


PADRAO_VIDEO_TITULO = re.compile(r"^\s*(watch|assista)\b")
PADRAO_OPINIAO_TITULO = re.compile(r"^\s*(opinion|opiniao|artigo de opiniao|editorial|commentary)\b")
PADRAO_RUIDO_FORTE = re.compile(
    r"\b(opiniao|opinion|travel insurance|seguro de viagem|my brother|my sister|my husband|my wife|"
    r"my son|my daughter|my mom|my dad|meu irmao|minhas irmas|meu pai|minha mae|meu falecido|"
    r"falecido irmao|falecida mae|falecido pai|ameaca de bomba|bomb threat|evacuacao de aviao|evacuation|"
    r"fundo fiduciario|fundos fiduciarios|fiduciary|"
    r"nao, obrigado|problemas financeiros)\b"
)
PADRAO_PESSOAL = re.compile(
    r"\b(?:gifting|giving away|oferecer|presentear|dar)\b[^.]{0,50}\b(?:tax[- ]free|isentos? de impostos)\b"
    r"|\b(?:family expectations|expectativas da familia)\b"
)
PADRAO_POLITICA_TITULO = re.compile(
    r"\b(parlamento|assembleia da republica|deputados|requerimento|audicao parlamentar|comissao parlamentar|"
    r"chama ministro|ministro ao parlamento)\b"
)
PADRAO_ORCAMENTO = re.compile(
    r"\b(orcamento|impostos|irs|iva|irc|taxas de juro|inflacao|divida publica|pib|salarios|funcionarios publicos|"
    r"contas publicas)\b"
)


def e_ruido(titulo: str, categoria: str, resumo: str) -> bool:
    """Verdadeiro para assuntos fora de finanças: política, entretenimento, desporto, casos sociais."""
    alvo_titulo = sem_acentos(titulo)
    alvo = sem_acentos(f"{titulo} {resumo[:300]}")
    if PADRAO_VIDEO_TITULO.search(alvo_titulo) or PADRAO_OPINIAO_TITULO.search(alvo_titulo):
        return True
    if PADRAO_RUIDO_FORTE.search(alvo_titulo) or PADRAO_PESSOAL.search(alvo_titulo):
        return True
    if PADRAO_POLITICA_TITULO.search(alvo_titulo) and not PADRAO_ORCAMENTO.search(alvo_titulo):
        return True
    # Ruído no título sem nenhuma palavra claramente de mercado no título: fora.
    if PADRAO_RUIDO.search(alvo_titulo) and not PADRAO_MERCADO.search(alvo_titulo):
        return True
    # Foco sempre no mercado financeiro: sem palavra de finanças ou mercado, fica fora.
    return not PADRAO_FORTE.search(alvo)
