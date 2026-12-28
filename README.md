# Finanças do Dia

Site pessoal de notícias financeiras de António. Atualiza-se sozinho todos os dias, sem computador ligado.

- **Site:** https://kn7py.github.io/noticias-financas/
- **Fontes:** feeds RSS públicos do Jornal de Negócios, ECO, InfoMoney, BBC Business, CNBC e MarketWatch.
- **Temas:** Mercados, Empresas, Economia e Mundo.
- **Custo:** zero. Usa GitHub Actions (geração) e GitHub Pages (hospedagem).

## Como funciona

1. O GitHub Actions corre o workflow `.github/workflows/atualizar.yml` todos os dias às 06:15 UTC (06:15 ou 07:15 em Lisboa, conforme a hora de verão).
2. O script `scripts/gerar_site.py` (só biblioteca padrão do Python) lê os feeds, limpa os resumos, remove duplicados, classifica por tema, traduz as notícias internacionais para português, junta notícias repetidas, busca as imagens e escreve `site/index.html`.
3. O GitHub Pages publica a pasta `site/`.

Para atualizar na hora: no GitHub, abrir **Actions → Atualizar notícias diárias → Run workflow**.

Para testar localmente: `python scripts/gerar_site.py` e abrir `site/index.html`.

## Seleção das notícias

- **Fora de finanças:** o script remove política, entretenimento, desporto, casos sociais, crime e saúde sem ligação a finanças (palavras-chave em português e inglês, categorias e títulos de vídeo). Notícias de finanças que falem de política (por exemplo, tarifas ou impostos) ficam.
- **Notícias repetidas:** notícias de fontes diferentes com o mesmo assunto são juntas num só cartão. O cartão mostra a fonte principal, a imagem e uma linha "Também em:" com ligações às outras fontes.

## Tradução e imagens

- **Tradução:** as notícias das fontes em inglês (BBC Business, CNBC, MarketWatch) são traduzidas para português de Portugal com o Google Translate público (sem chave). Se falhar, o script tenta o MyMemory; se ambos falharem, mantém o texto original e a página é gerada na mesma. As fontes em português aparecem primeiro dentro de cada tema.
- **Imagens:** cada cartão mostra a imagem do feed (`media:content`, `media:thumbnail`, `enclosure`) ou a `og:image` da página da notícia. As imagens são servidas em WebP com 680 px de largura através do weserv.nl (grátis, sem chave) e carregam com `loading="lazy"`. Se uma imagem não carregar, o cartão fica sem imagem, sem espaço vazio.

## Ficheiros

O gerador está dividido em módulos pequenos na pasta `scripts/`:

- `gerar_site.py`: ponto de entrada; corre tudo e escreve `site/index.html`.
- `config.py`: fontes (`FEEDS`), temas, palavras-chave e limites.
- `filtros.py`: palavras de finanças e de ruído (política, entretenimento, desporto, casos sociais) e a regra que remove o ruído.
- `util.py`: limpeza de texto, imagens, tradução e datas.
- `noticias.py`: leitura dos feeds, classificação por tema, tradução, agrupamento e seleção.
- `pagina.py`: HTML, CSS e JavaScript da página.

Para alterar fontes ou temas, editar `FEEDS` (e, se preciso, `PALAVRAS`) em `scripts/config.py`.
