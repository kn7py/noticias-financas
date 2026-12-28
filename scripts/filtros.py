"""Filtro de assuntos fora de finanças: política, entretenimento, desporto, casos sociais."""
from __future__ import annotations

import re

from config import PALAVRAS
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

# Palavras que indicam política, entretenimento, desporto, casos sociais ou crime.
RUIDO = {
    # política e conflitos
    "eleicao", "eleicoes", "eleitoral", "partido", "partidos", "parlamento", "deputado", "deputados",
    "senado", "senador", "senadores", "congresso", "votacao", "coligacao", "oposicao", "assembleia",
    "campanha", "candidato", "candidata", "diplomacia", "diplomatico", "diplomaticas", "embaixada",
    "relacoes diplomaticas", "corta relacoes", "ataque", "ataques", "atacado", "guerra", "militar",
    "militares", "missil", "misseis", "tropas", "exercito", "bombardeamento", "retaliacao", "retaliar",
    "inimigo", "infiltrado", "refens", "otan", "conflito", "armas", "armado", "governo", "ministro",
    "lula", "psd", "parlamentar",
    # entretenimento
    "ator", "atriz", "atores", "atrizes", "filme", "filmes", "serie", "series", "novela",
    "telenovela", "musica", "musical", "concerto", "cantor", "cantora", "banda", "album", "festival",
    "cinema", "bilheteira", "espectadores", "espetadores", "celebridade", "celebridades", "famoso",
    "famosa", "entretenimento", "reality show", "reality", "oscar", "emmy", "grammy",
    "passadeira vermelha", "televisao", "personagem", "temporada",
    # desporto
    "futebol", "jogo", "jogos", "equipa", "equipas", "campeonato", "liga", "treinador", "jogador",
    "jogadores", "golo", "golos", "olimpiadas", "olimpico", "olimpicos", "tenis", "boxe", "formula 1",
    "motogp", "selecao nacional", "estadio",
    # casos sociais, crime, saúde, estilo de vida
    "despejo", "despejos", "sem-abrigo", "sem abrigo", "idosa", "idoso", "idosos", "crime",
    "criminal", "homicidio", "assassinato", "prisao", "policia", "tribunal", "juiz", "juiza",
    "acusado", "condenado", "inquerito", "acidente", "incendio", "naufragio", "doenca", "hospital",
    "utente", "utentes", "medico", "medicos", "enfermeiros", "professores", "legistas", "morreu",
    "morte", "obito", "funeral", "ferias", "praia", "praias", "moda", "beleza", "horoscopo",
    "culinaria", "passageiros", "comboios", "ferroviarios", "turista", "turistas", "presentes",
    # o mesmo ruído em inglês (títulos das fontes internacionais)
    "election", "elections", "electoral", "parliament", "lawmakers", "senate", "senator", "congress",
    "campaign", "candidate", "government", "minister", "attack", "attacks", "war", "military",
    "missile", "missiles", "troops", "retaliation", "embassy", "diplomatic", "enemy", "refugees",
    "nato", "actor", "actress", "actors", "film", "films", "movie", "movies", "series", "show",
    "shows", "singer", "band", "album", "festival", "cinema", "box office", "viewers", "celebrity",
    "celebrities", "reality", "television", "tv", "season", "episode", "christmas presents", "presents",
    "football", "soccer", "match", "matches", "team", "teams", "league", "coach", "player", "players",
    "goal", "goals", "olympics", "olympic", "tennis", "boxing", "cup", "eviction", "evictions",
    "homeless", "court", "judge", "trial", "police", "crime", "murder", "jailed", "inquiry", "accident",
    "fire", "hospital", "patient", "patients", "doctors", "nurses", "teachers", "died", "death",
    "funeral", "holiday", "holidays", "beach", "beauty", "horoscope", "passengers", "railway", "rail",
    "trains", "tourists", "tourist", "travellers", "weather", "storm", "la nina", "el nino",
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
PADRAO_FINANCEIRO = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(FINANCEIRAS, key=len, reverse=True)) + r")\b")
PADRAO_RUIDO = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(RUIDO, key=len, reverse=True)) + r")\b")
PADRAO_VIDEO_TITULO = re.compile(r"^\s*(watch|assista)\b")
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
    if PADRAO_VIDEO_TITULO.search(alvo_titulo):
        return True
    if PADRAO_POLITICA_TITULO.search(alvo_titulo) and not PADRAO_ORCAMENTO.search(alvo_titulo):
        return True
    # Ruído no título sem nenhuma palavra de finanças no título: fora.
    if PADRAO_RUIDO.search(alvo_titulo) and not PADRAO_FINANCEIRO.search(alvo_titulo):
        return True
    if PADRAO_FINANCEIRO.search(alvo):
        return False
    return bool(PADRAO_RUIDO.search(alvo) or CATEGORIAS_RUIDO.search(sem_acentos(categoria)))
