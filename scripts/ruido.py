"""Palavras de ruído (política, entretenimento, desporto...) e palavras claramente de mercado."""
from __future__ import annotations

import re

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
    "motogp", "selecao nacional", "estadio", "derbi", "derby", "sporting", "benfica", "fc porto",
    "bomba", "ameaca de bomba", "evacuacao", "evacuado", "evacuados", "heranca", "herancas",
    "fundo fiduciario", "fundos fiduciarios",
    # casos sociais, crime, saúde, estilo de vida
    "despejo", "despejos", "sem-abrigo", "sem abrigo", "idosa", "idoso", "idosos", "crime",
    "criminal", "homicidio", "assassinato", "prisao", "policia", "tribunal", "juiz", "juiza",
    "acusado", "condenado", "inquerito", "acidente", "incendio", "naufragio", "doenca", "hospital",
    "utente", "utentes", "medico", "medicos", "enfermeiros", "professores", "legistas", "morreu",
    "morte", "obito", "funeral", "ferias", "praia", "praias", "moda", "beleza", "horoscopo",
    "culinaria", "passageiros", "comboios", "ferroviarios", "turista", "turistas", "presentes",
    # opinião e colunas de conselhos pessoais
    "opiniao", "artigo de opiniao", "meu irmao", "minhas irmas", "meu pai", "minha mae", "meu marido",
    "minha mulher", "meu filho", "minha filha", "meus pais", "seguro de viagem",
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
    "opinion", "my brother", "my sister", "my husband", "my wife", "my son", "my daughter", "my mom",
    "my dad", "my parents", "travel insurance", "medicare", "bomb threat", "evacuated", "evacuation",
    "inheritance", "late brother", "late father", "late mother", "fiduciary",
    # histórias pessoais ("Homem que...", "Mulher que...") sem palavras de mercado no título
    "man who", "woman who", "homem que", "mulher que",
}

# Palavras claramente de mercado: se o título tiver ruído (guerra, ataque, parlamento...),
# só passa quando tem uma destas palavras ou o nome de uma grande empresa.
MERCADO = {
    "bolsa", "bolsas", "mercado", "mercados", "juros", "taxa", "taxas", "inflacao", "fed", "bce",
    "banco central", "reserva federal", "tarifa", "tarifas", "comercio", "exportacoes", "importacoes",
    "pib", "economia", "economico", "economica", "divida", "deficit", "orcamento", "impostos", "imposto",
    "empresa", "empresas", "lucro", "lucros", "prejuizo", "prejuizos", "receita", "receitas", "resultados",
    "vendas", "faturacao", "dividendos", "obrigacoes", "dolar", "dolares", "euro", "libra", "iene", "ouro",
    "petroleo", "brent", "gas natural", "energia", "cripto", "criptomoedas", "bitcoin", "ethereum",
    "investimento", "investimentos", "investidor", "investidores", "fusao", "aquisicao", "ipo", "falencia",
    "credito", "emprestimo", "emprestimos", "chips", "semicondutores", "semicondutor", "gnl", "tecnologia",
    "inteligencia artificial", "recompra", "capitalizacao", "estimativas", "tregua comercial", "guerra comercial",
    "controlo de exportacoes", "s&p 500", "s&p", "nasdaq", "wall street", "wall st", "dax", "cac",
    "ftse", "stoxx", "psi",
    "oil", "gold", "stock", "stocks", "market", "markets", "shares", "yields", "bonds", "inflation", "tariffs",
    "tariff", "trade", "earnings", "profit", "revenue", "merger", "acquisition", "bank", "banks", "dollar",
    "crypto", "semiconductors", "semiconductor", "exports", "imports", "economy", "inflation", "rates",
    # grandes empresas (notícias de mercado em português e em inglês)
    "nvidia", "apple", "tesla", "microsoft", "alphabet", "google", "amazon", "meta", "openai", "spacex",
    "anthropic", "salesforce", "intel", "amd", "qualcomm", "tsmc", "broadcom", "oracle", "palantir",
    "jpmorgan", "goldman sachs", "morgan stanley", "berkshire", "boeing", "exxon", "chevron", "netflix",
    "moderna", "pfizer", "robinhood", "vistra", "nebius", "galp", "mcdonald", "mcdonalds",
    "realty income", "vici", "home depot", "homedepot", "pepsico", "pepsi",
}

PADRAO_MERCADO = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(MERCADO, key=len, reverse=True)) + r")\b")
PADRAO_RUIDO = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in sorted(RUIDO, key=len, reverse=True)) + r")\b")
