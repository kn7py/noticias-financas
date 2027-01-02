# Finanças do Dia

Site pessoal de notícias financeiras de António. Atualiza-se sozinho duas vezes por dia, sem computador ligado.

- **Site:** https://kn7py.github.io/noticias-financas/
- **Foco:** o mercado financeiro, com prioridade ao mercado dos EUA (Wall Street, Fed, empresas e tecnologia) e às notícias do AS Club (ações, resultados, chips, IA, energia). As notícias dos EUA e do AS Club aparecem primeiro; as outras fontes portuguesas e a BBC preenchem no máximo 3 cartões por tema.
- **Portefólio:** Nvidia (NVDA), Amazon (AMZN), McDonald's (MCD), Realty Income (O), VICI Properties (VICI), Home Depot (HD) e PepsiCo (PEP).
- **Fontes:** AS Club (página pública `/noticias`, lida diretamente porque não tem RSS ativo), feeds RSS públicos da CNBC (Markets, Business, Economy e Top), MarketWatch (Top Stories e Bulletins), Investing.com, BBC Business, Jornal de Negócios, ECO e InfoMoney.
- **Temas:** Mercados, Empresas, Economia e Mundo.
- **Custo:** zero. Usa GitHub Actions (geração), GitHub Pages (hospedagem), Yahoo Finance (cotações), Alpha Vantage (resultados e estimativas), ForexFactory (agenda macro), Google (logotipos) e Resend (email).

## Como funciona

1. O GitHub Actions corre o workflow `.github/workflows/atualizar.yml` duas vezes por dia: às 06:15 UTC (manhã em Lisboa) e às 21:45 UTC (depois do fecho de Wall Street).
2. O script `scripts/gerar_site.py` (só biblioteca padrão do Python) lê os feeds, limpa os resumos, remove duplicados, classifica por tema, traduz as notícias internacionais para português, busca as imagens, lê as cotações, os dividendos e a agenda, e escreve `site/index.html` e `site/logos/`.
3. O GitHub Pages publica a pasta `site/`.
4. Ao domingo (17:00 UTC), o workflow `.github/workflows/semanal.yml` verifica ligações e imagens do site publicado e envia o boletim semanal por email.

Para atualizar na hora: no GitHub, abrir **Actions → Atualizar notícias duas vezes por dia → Run workflow**.

Para testar localmente: `python scripts/gerar_site.py` e abrir `site/index.html`.

## Seleção das notícias

- **Foco no mercado:** notícias do AS Club, de fontes americanas (CNBC Markets, CNBC Business, CNBC Economy, MarketWatch, Investing.com) ou com palavras do mercado americano (Wall Street, S&P 500, Nasdaq, Fed, Treasuries, dólar, Nvidia, Apple, Tesla, semicondutores, tarifas, etc.) têm prioridade e podem ocupar até 5 lugares por fonte e tema. As restantes fontes (Jornal de Negócios, ECO, InfoMoney, BBC Business, CNBC Top sem tema americano) ficam limitadas a 1 cartão por fonte e 3 por tema.
- **AS Club:** os cartões do AS Club surgem com o título e a imagem, como nas publicações do AS News, e o título já está em português de Portugal. As notícias do AS Club sem palavras de finanças ou mercado são descartadas. A página pública é lida com 2 tentativas, tempo limite de 20 segundos e limite de 10 MB; se falhar (rede, erro do servidor ou mudança de layout), o AS Club fica de fora dessa atualização, o rodapé indica a falha e o site é gerado na mesma com as outras fontes. Se nenhuma fonte responder, a página anterior fica intacta.
- **Foco sempre no mercado financeiro:** cada notícia tem de ter pelo menos uma palavra de finanças ou mercado (no título ou no resumo) para entrar na página. Política, conflitos militares, entretenimento, desporto, casos sociais, crime e saúde ficam de fora, tal como colunas de conselhos pessoais (heranças, reformas, "o meu irmão..."), histórias pessoais sem palavras de mercado ("Homem que...") e ofertas isentas de impostos entre familiares. Se o título tiver uma palavra de ruído (guerra, ataque, parlamento, congresso), só passa quando tem também uma palavra claramente de mercado (bolsa, juros, tarifas, inflação, petróleo, chips, Fed, empresa conhecida) ou o nome de uma grande empresa.
- **Notícias repetidas:** notícias de fontes diferentes com o mesmo assunto são juntas num só cartão. O cartão mostra a fonte principal, a imagem e uma linha "Também em:" com ligações às outras fontes.

## Na página

- **Movimentos fortes das suas empresas:** faixa no topo só quando uma empresa do portefólio varia mais de 2,5% no dia, com a notícia mais ligada.
- **O meu portefólio:** bloco no topo com o último fecho e a variação do dia das 7 empresas. Se a leitura falhar, o bloco não aparece.
- **Calendário de dividendos:** planilha escura ao estilo getquin com os 12 meses, barras e os logotipos das empresas do portefólio que costumam pagar em cada mês. Tocar num mês mostra os nomes. Os logotipos são descarregados para `site/logos/`; se falharem, aparece a inicial da empresa.
- **Fecho de Wall Street:** bloco com o último fecho do S&P 500 e do Nasdaq e a variação do dia (Yahoo Finance, sem chave). Se a leitura falhar, o bloco não aparece.
- **Calendário do mercado:** próximos resultados de empresas (★ nas do portefólio, com estimativa de lucro por ação quando existe), decisões da Fed (datas publicadas pela Fed) e dados importantes dos EUA (inflação, emprego, PIB, PCE) da semana. As datas são previstas e podem mudar.
- **Mais falado esta semana:** os 4 temas mais presentes nos títulos das últimas 168 horas (chips e IA, Fed e juros, tarifas e China, petróleo e energia, etc.).
- **Fim de semana:** ao sábado e ao domingo, um bloco extra com o fecho da semana e o que vem a seguir.
- **Resumo do dia:** até quatro linhas com a notícia principal de cada tema.
- **Destaques:** os três cartões principais (com preferência a notícias dos EUA e do AS Club, com imagem, um por tema). Cada destaque tem uma linha "Porque importa" gerada por regras simples.
- **Selos de movimento:** etiquetas como "Subida forte", "Queda forte", "Perto de máximos" ou "Volatilidade" quando o título tem palavras desse tipo.
- **Tom das notícias do portefólio:** selo "▲ Positivo", "• Neutro" ou "▼ Negativo" nos cartões das suas empresas, por palavras do título e do resumo.
- **Empresas e cotações:** cada cartão com empresa conhecida mostra o ticker (botão que filtra só essa empresa) e uma ligação "Ver cotação" para o Yahoo Finance.
- **Filtros:** Tudo, EUA, PT & Mundo, ★ Guardados, ★ Portefólio e Fusões & aquisições; atalhos "EUA · Big Tech", "EUA · Fed & juros", "EUA · Energia" e "EUA · Bancos"; filtro por setor (só os setores presentes) e por empresa (tickers presentes).
- **Glossário no toque:** palavras como yield, guidance, lock-up, sell-off, inflação, juros ou PIB aparecem sublinhadas nos resumos e abrem uma explicação curta. Há também uma lista fechada no fim da página.
- **Só o essencial:** botão que esconde imagens, resumos e etiquetas e deixa só títulos e fontes.
- **Notícias lidas e guardados:** ao tocar num cartão, fica marcado como lido neste telemóvel; o botão ☆ Guardar guarda em ★ Guardados (no `localStorage`).
- **Horas relativas:** a hora de cada notícia aparece como "há 20 min" ou "há 3 h" e atualiza-se sozinha.
- **App no telemóvel:** o site pode ser adicionado ao ecrã principal (manifest, ícones e service worker).

## Boletim semanal por email

O workflow `semanal.yml` corre ao domingo e envia um email com o portefólio (cotações, notícias e tom das notícias), as principais notícias de mercado, os temas da semana e a agenda (com estimativas). Usa o [Resend](https://resend.com) (plano gratuito, sem bibliotecas extra; a API é chamada por HTTPS).

Para ativar, criar uma conta gratuita no Resend, criar uma chave de API e guardar no GitHub em **Settings → Secrets and variables → Actions**:

- `RESEND_API_KEY`: a chave da API do Resend.
- `EMAIL_TO`: o email que recebe o boletim (pode ter vários, separados por vírgula).
- `EMAIL_FROM` (opcional): o remetente. Sem domínio próprio, deixar o valor por defeito `Finanças do Dia <onboarding@resend.dev>`, que só envia para o email da conta Resend.

Sem estes segredos, o workflow corre na mesma e o boletim não é enviado.

## Tradução e imagens

- **Tradução:** as notícias das fontes em inglês (BBC Business, CNBC, MarketWatch) são traduzidas para português de Portugal com o Google Translate público (sem chave). Se falhar, o script tenta o MyMemory; se ambos falharem, mantém o texto original e a página é gerada na mesma. As fontes em português aparecem primeiro dentro de cada tema.
- **Imagens:** cada cartão mostra a imagem do feed (`media:content`, `media:thumbnail`, `enclosure`) ou a `og:image` da página da notícia. As imagens são servidas em WebP com 680 px de largura através do weserv.nl (grátis, sem chave) e carregam com `loading="lazy"`. Se uma imagem não carregar, o cartão fica sem imagem, sem espaço vazio.

## Ficheiros

O gerador está dividido em módulos pequenos na pasta `scripts/`:

- `gerar_site.py`: ponto de entrada; corre tudo e escreve `site/index.html`.
- `config.py`: fontes (`FEEDS`), temas, palavras-chave, portefólio e limites.
- `ruido.py`: palavras de ruído (política, entretenimento, desporto, casos sociais) e palavras claramente de mercado.
- `filtros.py`: palavras de finanças e a regra que remove o ruído.
- `setores.py`: etiquetas de setor dos cartões.
- `portfolio.py`: empresas do portefólio, deteção de tickers e cotações (Yahoo Finance).
- `impacto.py`: selos de movimento, linha "Porque importa", fusões e aquisições e ligação à cotação.
- `movimentos.py`: movimentos fortes do portefólio com a notícia ligada.
- `tom.py`: tom das notícias (positivo, negativo, neutro).
- `dividendos.py`: calendário de dividendos (meses e logotipos).
- `glossario.py`: glossário do mercado e marcação de termos.
- `calendario.py`: resultados (com estimativas), Fed e dados dos EUA (fontes gratuitas).
- `semana.py`: temas da semana, fecho semanal e bloco de fim de semana.
- `extras.py`: blocos e filtros novos da página.
- `util.py`: limpeza de texto, imagens, tradução, datas e cotações de Wall Street.
- `asclub.py`: leitura da página pública de notícias do AS Club (com nova tentativa, tempo limite e limite de tamanho).
- `selecao.py`: remove duplicados e escolhe os candidatos de cada tema (EUA e AS Club primeiro).
- `noticias.py`: leitura dos feeds, classificação por tema, tradução e agrupamento.
- `pagina.py`: HTML da página única.
- `estilos.py`: CSS e favicon da página.
- `estilos_extra.py`: CSS dos blocos novos (movimentos, dividendos, tom, glossário).
- `appjs.py`: JavaScript da página (tema, filtros, lidas, guardados, glossário, só o essencial, horas relativas).
- `carteira.py`: aba Carteira (HTML, CSS e JavaScript). Importa o Excel da XTB no telemóvel, confere os totais e mostra resumo, posições, rendimento, evolução, planeamento (rebalanceamento e simulador), impostos, movimentos e backup. Os dados ficam no localStorage.
- `carteira_js1.py`: leitura do ficheiro .xlsx da XTB (zip + XML, sem bibliotecas) e conferência dos totais.
- `carteira_js2.py`: metadados dos ativos, XIRR, TWR, série mensal estimada, risco, dividendos, alocações e raio-X dos ETFs.
- `carteira_js3.py`: formatação, gráficos e vistas Resumo, Posições, Rendimento e Evolução.
- `carteira_js4.py`: planeamento, impostos, movimentos, dados/backup, importação e eventos.
- `carteira_js5.py`: Mercado — cotações em tempo real através de um Worker com palavra-chave, cache no telemóvel, histórico real e benchmark (S&P 500), dividendos de mercado, lista de acompanhamento e alertas de preço.
- `cotacoes/worker.js`: Worker (Freebuff Sites/Cloudflare) que pede cotações e histórico ao Yahoo Finance (com Stooq como alternativa) e exige o segredo `CHAVE` no cabeçalho `X-Chave`. Só recebe tickers.
- `pwa.py`: manifest, service worker e ícones para abrir o site como app no telemóvel.
- `boletim.py`: boletim semanal por email (Resend).
- `verificar_links.py`: verifica ligações e imagens do site publicado.

Para alterar fontes, temas ou o portefólio, editar `FEEDS`, `PALAVRAS` ou `PORTFOLIO_TICKERS` em `scripts/config.py`, `PORTFOLIO` em `scripts/portfolio.py` e `DIVIDENDOS` em `scripts/dividendos.py`.
