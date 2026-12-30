# Finanças do Dia

Site pessoal de notícias financeiras de António. Atualiza-se sozinho duas vezes por dia, sem computador ligado.

- **Site:** https://kn7py.github.io/noticias-financas/
- **Foco:** o mercado financeiro, com prioridade ao mercado dos EUA (Wall Street, Fed, empresas e tecnologia) e às notícias do AS Club (ações, resultados, chips, IA, energia). As notícias dos EUA e do AS Club aparecem primeiro; as outras fontes portuguesas e a BBC preenchem no máximo 3 cartões por tema.
- **Fontes:** AS Club (página pública `/noticias`, lida diretamente porque não tem RSS ativo), feeds RSS públicos da CNBC (Markets, Business, Economy e Top), MarketWatch (Top Stories e Bulletins), Investing.com, BBC Business, Jornal de Negócios, ECO e InfoMoney.
- **Temas:** Mercados, Empresas, Economia e Mundo.
- **Custo:** zero. Usa GitHub Actions (geração) e GitHub Pages (hospedagem).

## Como funciona

1. O GitHub Actions corre o workflow `.github/workflows/atualizar.yml` duas vezes por dia: às 06:15 UTC (manhã em Lisboa) e às 21:45 UTC (depois do fecho de Wall Street).
2. O script `scripts/gerar_site.py` (só biblioteca padrão do Python) lê os feeds, limpa os resumos, remove duplicados, classifica por tema, traduz as notícias internacionais para português, busca as imagens, lê o fecho de Wall Street e escreve `site/index.html`.
3. O GitHub Pages publica a pasta `site/`.

Para atualizar na hora: no GitHub, abrir **Actions → Atualizar notícias duas vezes por dia → Run workflow**.

Para testar localmente: `python scripts/gerar_site.py` e abrir `site/index.html`.

## Seleção das notícias

- **Foco no mercado:** notícias do AS Club, de fontes americanas (CNBC Markets, CNBC Business, CNBC Economy, MarketWatch, Investing.com) ou com palavras do mercado americano (Wall Street, S&P 500, Nasdaq, Fed, Treasuries, dólar, Nvidia, Apple, Tesla, semicondutores, tarifas, etc.) têm prioridade e podem ocupar até 5 lugares por fonte e tema. As restantes fontes (Jornal de Negócios, ECO, InfoMoney, BBC Business, CNBC Top sem tema americano) ficam limitadas a 1 cartão por fonte e 3 por tema.
- **AS Club:** os cartões do AS Club surgem com o título e a imagem, como nas publicações do AS News, e o título já está em português de Portugal. As notícias do AS Club sem palavras de finanças ou mercado são descartadas. A página pública é lida com 2 tentativas, tempo limite de 20 segundos e limite de 10 MB; se falhar (rede, erro do servidor ou mudança de layout), o AS Club fica de fora dessa atualização, o rodapé indica a falha e o site é gerado na mesma com as outras fontes. Se nenhuma fonte responder, a página anterior fica intacta.
- **Foco sempre no mercado financeiro:** cada notícia tem de ter pelo menos uma palavra de finanças ou mercado (no título ou no resumo) para entrar na página. Política, conflitos militares, entretenimento, desporto, casos sociais, crime e saúde ficam de fora, tal como colunas de conselhos pessoais (heranças, reformas, "o meu irmão..."), histórias pessoais sem palavras de mercado ("Homem que...") e ofertas isentas de impostos entre familiares. Se o título tiver uma palavra de ruído (guerra, ataque, parlamento, congresso), só passa quando tem também uma palavra claramente de mercado (bolsa, juros, tarifas, inflação, petróleo, chips, Fed, empresa conhecida) ou o nome de uma grande empresa.
- **Notícias repetidas:** notícias de fontes diferentes com o mesmo assunto são juntas num só cartão. O cartão mostra a fonte principal, a imagem e uma linha "Também em:" com ligações às outras fontes.

## Na página

- **Fecho de Wall Street:** um bloco no topo com o último fecho do S&P 500 e do Nasdaq e a variação do dia (Yahoo Finance, sem chave). Se a leitura falhar, o bloco não aparece.
- **Resumo do dia:** até quatro linhas com a notícia principal de cada tema, logo abaixo do fecho.
- **Destaques:** os três cartões principais (com preferência a notícias dos EUA e com imagem, um por tema), no topo da lista.
- **Etiquetas de setor:** cada cartão mostra até duas etiquetas (Fed & Juros, Cripto, Tecnologia, Energia, Bancos, Automóvel, Saúde, Defesa, Consumo & Retalho, Imobiliário), com base nas palavras do título e do resumo já traduzidos.
- **Filtro de região:** botões no topo para ver Tudo, EUA, PT & Mundo ou ★ Guardados. A escolha fica guardada no telemóvel.
- **Filtro de setor:** uma segunda fila de botões mostra só os setores que existem na página; combina com o filtro de região.
- **Notícias lidas:** ao tocar num cartão, ele fica marcado como lido (mais apagado e com a etiqueta "Lida") neste telemóvel, guardado no `localStorage`. A barra tem "Ocultar lidas", "Marcar todas como lidas" e o número de notícias por ler.
- **Guardar para ler depois:** o botão ☆ Guardar em cada cartão guarda a notícia em ★ Guardados (no `localStorage`).
- **Horas relativas:** a hora de cada notícia aparece como "há 20 min" ou "há 3 h"; a página atualiza esse texto sozinha enquanto está aberta.
- **App no telemóvel:** o site pode ser adicionado ao ecrã principal (manifest, ícones e service worker). Depois de aberto uma vez, abre mesmo com rede fraca; a página continua a ir buscar a versão nova quando há rede.

## Tradução e imagens

- **Tradução:** as notícias das fontes em inglês (BBC Business, CNBC, MarketWatch) são traduzidas para português de Portugal com o Google Translate público (sem chave). Se falhar, o script tenta o MyMemory; se ambos falharem, mantém o texto original e a página é gerada na mesma. As fontes em português aparecem primeiro dentro de cada tema.
- **Imagens:** cada cartão mostra a imagem do feed (`media:content`, `media:thumbnail`, `enclosure`) ou a `og:image` da página da notícia. As imagens são servidas em WebP com 680 px de largura através do weserv.nl (grátis, sem chave) e carregam com `loading="lazy"`. Se uma imagem não carregar, o cartão fica sem imagem, sem espaço vazio.

## Ficheiros

O gerador está dividido em módulos pequenos na pasta `scripts/`:

- `gerar_site.py`: ponto de entrada; corre tudo e escreve `site/index.html`.
- `config.py`: fontes (`FEEDS`), temas, palavras-chave e limites.
- `ruido.py`: palavras de ruído (política, entretenimento, desporto, casos sociais) e palavras claramente de mercado.
- `filtros.py`: palavras de finanças e a regra que remove o ruído.
- `setores.py`: etiquetas de setor dos cartões.
- `util.py`: limpeza de texto, imagens, tradução, datas e cotações de Wall Street.
- `asclub.py`: leitura da página pública de notícias do AS Club (com nova tentativa, tempo limite e limite de tamanho).
- `selecao.py`: remove duplicados e escolhe os candidatos de cada tema (EUA e AS Club primeiro).
- `noticias.py`: leitura dos feeds, classificação por tema, tradução e agrupamento.
- `pagina.py`: HTML da página única.
- `estilos.py`: CSS e favicon da página.
- `appjs.py`: JavaScript da página (tema, filtros, lidas, guardados, horas relativas).
- `pwa.py`: manifest, service worker e ícones para abrir o site como app no telemóvel.

Para alterar fontes ou temas, editar `FEEDS` (e, se preciso, `PALAVRAS`) em `scripts/config.py`.
