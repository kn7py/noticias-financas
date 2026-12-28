"""Gera o HTML final da página única."""
from __future__ import annotations

from datetime import datetime

from config import FEEDS, LISBOA, TEMAS
from util import data_longa, esc, hora_curta, iso_local, url_imagem_leve

CSS = """
:root{--bg:#f6f6f3;--card:#ffffff;--text:#16181a;--muted:#5d646b;--line:#e3e5e2;--accent:#0b6b4f;--accent-soft:#e6f2ec;--chip:#eef0ed;--shadow:0 1px 2px rgba(0,0,0,.04)}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]){--bg:#0f1214;--card:#171b1e;--text:#e9ecee;--muted:#9aa4ab;--line:#262c30;--accent:#59d19e;--accent-soft:#163027;--chip:#1d2327;--shadow:none}}
:root[data-tema="escuro"]{--bg:#0f1214;--card:#171b1e;--text:#e9ecee;--muted:#9aa4ab;--line:#262c30;--accent:#59d19e;--accent-soft:#163027;--chip:#1d2327;--shadow:none}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:17px;line-height:1.5}
.wrap{max-width:680px;margin:0 auto;padding:0 16px 48px}
header.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:saturate(1.4) blur(10px);-webkit-backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--line)}
.top-in{max-width:680px;margin:0 auto;padding:12px 16px 10px;display:flex;align-items:center;gap:12px}
.brand{flex:1;min-width:0}
.brand h1{margin:0;font-size:1.32rem;line-height:1.15;letter-spacing:-.02em;font-weight:800}
.brand h1 a{color:inherit;text-decoration:none}
.brand h1 span{color:var(--accent)}
.atualizado{margin:2px 0 0;font-size:.8rem;color:var(--muted)}
.atualizado strong{color:var(--text);font-weight:600}
.tema-btn{flex:none;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--text);font-size:1.1rem;cursor:pointer;display:grid;place-items:center;line-height:1}
.tema-btn:active{transform:scale(.95)}
nav.temas{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;max-width:680px;margin:0 auto;scrollbar-width:none}
nav.temas::-webkit-scrollbar{display:none}
nav.temas a{flex:none;padding:6px 13px;border-radius:999px;background:var(--chip);color:var(--text);text-decoration:none;font-size:.86rem;font-weight:600}
main{padding-top:6px}
section.tema{margin-top:22px;scroll-margin-top:92px}
section.tema h2{display:flex;align-items:baseline;gap:8px;margin:0 0 10px;font-size:1.02rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
section.tema h2 small{font-size:.72rem;color:var(--muted);font-weight:600;letter-spacing:0}
article.noticia{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 15px 12px;margin:0 0 10px;box-shadow:var(--shadow)}
article.noticia h3{margin:0 0 5px;font-size:1.08rem;line-height:1.32;letter-spacing:-.01em;font-weight:700}
article.noticia h3 a{color:inherit;text-decoration:none}
article.noticia h3 a:hover,article.noticia h3 a:focus{color:var(--accent);text-decoration:underline;text-underline-offset:2px}
article.noticia figure.foto{margin:0 0 10px;border-radius:10px;overflow:hidden;background:var(--chip);aspect-ratio:16/9}
article.noticia figure.foto img{display:block;width:100%;height:100%;object-fit:cover}
article.noticia p.resumo{margin:0 0 8px;color:var(--muted);font-size:.92rem;line-height:1.45}
article.noticia .meta{margin:0;display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:.78rem;color:var(--muted)}
article.noticia .fonte{background:var(--accent-soft);color:var(--accent);font-weight:700;padding:2px 8px;border-radius:999px}
article.noticia .sep{opacity:.5}
article.noticia .outras{margin:6px 0 0;font-size:.78rem;color:var(--muted)}
article.noticia .outras a{color:var(--accent);text-decoration:none;font-weight:600}
.vazio{color:var(--muted);font-size:.9rem;margin:0 0 10px}
footer.rodape{margin-top:34px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.8rem;line-height:1.55}
footer.rodape p{margin:0 0 6px}
@media (max-width:380px){body{font-size:16px}.brand h1{font-size:1.18rem}}
"""

JS = """
(function(){try{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){document.documentElement.setAttribute('data-tema',t);}}catch(e){}
function icone(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;document.querySelector('.tema-btn').textContent=escuro?'\\u2600\\uFE0E':'\\u263D';document.querySelector('.tema-btn').setAttribute('aria-label',escuro?'Mudar para modo claro':'Mudar para modo escuro');}
window.addEventListener('DOMContentLoaded',function(){icone();document.querySelector('.tema-btn').addEventListener('click',function(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;var novo=escuro?'claro':'escuro';document.documentElement.setAttribute('data-tema',novo);try{localStorage.setItem('tema',novo);}catch(e){}icone();});});})();
"""

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b6b4f'/%3E%3Cpath d='M14 42l10-12 9 7 14-19' fill='none' stroke='%23fff' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"


def gerar_html(por_tema: dict[str, list[dict]], agora: datetime, total: int, falhas: int) -> str:
    nav = "".join(
        f'<a href="#{t}">{rotulo}</a>' for t, rotulo in TEMAS if por_tema.get(t)
    )
    secoes = []
    for tema, rotulo in TEMAS:
        lista = por_tema.get(tema) or []
        if not lista:
            continue
        cartoes = []
        for n in lista:
            resumo = f'<p class="resumo">{esc(n["resumo"])}</p>' if n["resumo"] else ""
            foto = ""
            if n.get("imagem"):
                foto = (
                    '<figure class="foto">'
                    f'<img src="{esc(url_imagem_leve(n["imagem"]))}" data-orig="{esc(n["imagem"])}" '
                    f'alt="{esc(n["titulo"])}" width="680" height="383" loading="lazy" decoding="async" '
                    'referrerpolicy="no-referrer" '
                    "onerror=\"if(!this.dataset.f){this.dataset.f='1';this.src=this.dataset.orig}else{var f=this.closest('figure');if(f)f.remove()}\">"
                    '</figure>'
                )
            cartoes.append(
                '<article class="noticia">'
                f'<h3><a href="{esc(n["link"])}" target="_blank" rel="noopener noreferrer">{esc(n["titulo"])}</a></h3>'
                f'{foto}'
                f'{resumo}'
                '<p class="meta">'
                f'<span class="fonte">{esc(n["fonte"])}</span>'
                '<span class="sep">·</span>'
                f'<time datetime="{iso_local(n["data"])}">{esc(hora_curta(n["data"], agora))}</time>'
                '</p>'
                + (
                    '<p class="outras">Também em: '
                    + ", ".join(
                        f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{esc(fonte)}</a>'
                        for fonte, link in n.get("outras", [])
                    )
                    + '</p>'
                    if n.get("outras") else ""
                )
                + '</article>'
            )
        secoes.append(
            f'<section class="tema" id="{tema}">'
            f'<h2>{rotulo} <small>{len(lista)}</small></h2>'
            + "".join(cartoes)
            + "</section>"
        )

    if not secoes:
        secoes.append('<p class="vazio">Não foi possível carregar notícias nesta atualização. A página será atualizada novamente amanhã.</p>')

    atualizado = esc(data_longa(agora))
    ano = agora.astimezone(LISBOA).year
    nota = ""
    if falhas:
        nota = f"<p>Nesta atualização, {falhas} de {len(FEEDS)} fontes não responderam.</p>"

    return f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b6b4f" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1214" media="(prefers-color-scheme: dark)">
<meta name="description" content="Notícias de mercados, empresas, economia e mundo, atualizadas todos os dias.">
<title>Finanças do Dia — notícias de António</title>
<link rel="icon" href="{FAVICON}">
<script>try{{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){{document.documentElement.setAttribute('data-tema',t);}}}}catch(e){{}}</script>
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <div class="top-in">
    <div class="brand">
      <h1><a href="#topo">Finanças<span>.</span>do Dia</a></h1>
      <p class="atualizado">Atualizado em <strong>{atualizado}</strong> (Lisboa)</p>
    </div>
    <button class="tema-btn" type="button" aria-label="Mudar entre modo claro e escuro">☽</button>
  </div>
</header>
<nav class="temas" aria-label="Temas">{nav}</nav>
<main class="wrap" id="topo">
{''.join(secoes)}
<footer class="rodape">
  <p>{total} notícias de {len(FEEDS)} fontes públicas, com foco no mercado dos EUA (Wall Street, Fed, empresas e tecnologia): CNBC, MarketWatch, Investing.com e BBC Business, mais Jornal de Negócios, ECO e InfoMoney. Os títulos e resumos das fontes internacionais são traduzidos automaticamente para português e podem ter pequenos erros; toque num título para ler a notícia completa na fonte original.</p>
  {nota}
  <p>Esta página é gerada automaticamente todos os dias de manhã e não tem publicidade nem rastreio.</p>
  <p>© {ano} · Página pessoal de António</p>
</footer>
</main>
<script>{JS}</script>
</body>
</html>
"""
