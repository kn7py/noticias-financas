"""Configuração do site: fontes RSS, temas, palavras-chave e limites."""
from __future__ import annotations

from pathlib import Path
try:
    from zoneinfo import ZoneInfo

    LISBOA = ZoneInfo("Europe/Lisbon")
except Exception:  # sem base de dados de fusos horários: usa UTC
    from datetime import timezone

    LISBOA = timezone.utc

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "site" / "index.html"
SITE_URL = "https://kn7py.github.io/noticias-financas/"

# Empresas do portefólio de António (usadas no filtro e nos blocos da página).
PORTFOLIO_TICKERS = {"NVDA", "AMZN", "MCD", "O", "VICI", "LOW", "PEP"}

USER_AGENT = "Mozilla/5.0 (compatible; NoticiasFinancas/1.0; +https://github.com/kn7py/noticias-financas)"

# Página pública do AS Club (notícias de mercado em português; lida diretamente, sem RSS).
AS_CLUB_URL = "https://www.asclub.pt/noticias"

# (nome da fonte, url, idioma, tema por omissão, só finanças?)
FEEDS = [
    ("AS Club", AS_CLUB_URL, "pt", "mercados", True),
    ("Jornal de Negócios", "https://www.jornaldenegocios.pt/rss", "pt", "economia", False),
    ("ECO", "https://eco.sapo.pt/feed/", "pt", "economia", False),
    ("InfoMoney", "https://www.infomoney.com.br/feed/", "pt", "economia", True),
    ("CNBC Markets", "https://www.cnbc.com/id/20910258/device/rss/rss.html", "en", "mercados", False),
    ("CNBC Business", "https://www.cnbc.com/id/10001147/device/rss/rss.html", "en", "empresas", False),
    ("CNBC Economy", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664", "en", "economia", False),
    ("CNBC Top", "https://www.cnbc.com/id/100003114/device/rss/rss.html", "en", "mundo", False),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories", "en", "mercados", False),
    ("MarketWatch Bulletins", "https://feeds.content.dowjones.io/public/rss/mw_bulletins", "en", "mercados", False),
    ("Investing.com", "https://www.investing.com/rss/news_25.rss", "en", "mercados", False),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "en", "mundo", False),
]

# Fontes centradas no mercado dos EUA (têm prioridade).
FONTES_EUA = {
    "CNBC Markets", "CNBC Business", "CNBC Economy",
    "MarketWatch", "MarketWatch Bulletins", "Investing.com",
}

# Fontes prioritárias: mercado dos EUA e AS Club (notícias de mercado em português).
FONTES_PRIORITARIAS = FONTES_EUA | {"AS Club"}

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
        "dax", "cac", "ftse", "wall street", "nasdaq", "s&p", "obrigacoes", "dividendos",
        "cambio", "dolar", "euro", "libra", "iene", "cripto", "bitcoin", "ethereum", "ouro",
        "petroleo", "brent", "commodities", "juros", "yields", "stocks", "stock market", "markets",
        "market", "shares", "currencies", "currency", "oil", "gold", "bitcoin", "crypto",
        "bond yields", "treasury", "wall street", "futures", "rally", "selloff", "ipo", "analise tecnica",
        "sobe", "sobem", "subida", "cai", "caem", "queda", "afunda", "afundam", "dispara", "disparam",
        "recua", "recuam", "recupera", "recuperam", "valoriza", "desvaloriza", "estimativas", "analistas",
        "pre-market", "after-hours", "recompra", "capitalizacao", "maximos", "minimos", "semicondutores",
        "semicondutor", "chips", "ciber", "ciberseguranca", "gnl", "potencial de subida", "futuros",
    ],
    "empresas": [
        "empresa", "empresas", "negocios", "resultados", "lucros", "prejuizos", "receitas", "faturacao",
        "fusao", "aquisicao", "compra", "venda", "banca", "banco", "bancos", "seguradora", "energia",
        "telecom", "startup", "startups", "industria", "fabrica", "fabricas", "grupo", "holding",
        "gestao", "ceo", "administracao", "despedimento", "despedimentos", "contratacao", "greve",
        "company", "companies", "earnings", "profit", "revenue", "merger", "acquisition", "takeover",
        "bank", "banks", "airline", "airlines", "retail", "tesla", "apple", "nvidia", "openai",
        "billion", "deal", "stake", "shares", "layoffs", "factory", "business", "firm",
        "spacex", "anthropic", "salesforce", "alphabet", "google", "microsoft", "meta", "amazon",
        "intel", "amd", "broadcom", "oracle", "palantir", "exxon", "chevron", "boeing", "robinhood",
        "vistra", "nebius", "nio", "investimento", "investimentos", "participacao", "energetica",
        "energeticas", "encomenda", "encomendas", "fornecedor", "fornecedores", "inteligencia artificial",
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
        "tregua comercial", "guerra comercial", "restricoes", "restricao", "controlo de exportacoes",
        "export controls",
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
MAX_POR_FONTE_SECUNDARIA = 1
MAX_SECUNDARIAS_POR_TEMA = 3
CANDIDATOS_POR_TEMA = 30
CANDIDATOS_POR_FONTE = 12
