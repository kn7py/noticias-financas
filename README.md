# Finanças do Dia

Site pessoal de notícias financeiras de António. Atualiza-se sozinho todos os dias, sem computador ligado.

- **Site:** https://kn7py.github.io/noticias-financas/
- **Fontes:** feeds RSS públicos do Jornal de Negócios, ECO, InfoMoney, BBC Business, CNBC e MarketWatch.
- **Temas:** Mercados, Empresas, Economia e Mundo.
- **Custo:** zero. Usa GitHub Actions (geração) e GitHub Pages (hospedagem).

## Como funciona

1. O GitHub Actions corre o workflow `.github/workflows/atualizar.yml` todos os dias às 06:15 UTC (06:15 ou 07:15 em Lisboa, conforme a hora de verão).
2. O script `scripts/gerar_site.py` (só biblioteca padrão do Python) lê os feeds, limpa os resumos, remove duplicados, classifica por tema e escreve `site/index.html`.
3. O GitHub Pages publica a pasta `site/`.

Para atualizar na hora: no GitHub, abrir **Actions → Atualizar notícias diárias → Run workflow**.

Para testar localmente: `python scripts/gerar_site.py` e abrir `site/index.html`.

## Alterar fontes ou temas

Editar a lista `FEEDS` (e, se preciso, `PALAVRAS`) no início de `scripts/gerar_site.py`.
