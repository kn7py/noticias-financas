"""CSS e favicon da página (separados para manter os ficheiros pequenos)."""
from __future__ import annotations

from estilos_extra import CSS_EXTRA
from carteira import CARTEIRA_CSS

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
section.tema{margin-top:22px;scroll-margin-top:150px}
section.tema h2{display:flex;align-items:baseline;gap:8px;margin:0 0 10px;font-size:1.02rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
section.tema h2 small{font-size:.72rem;color:var(--muted);font-weight:600;letter-spacing:0}
article.noticia{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 15px 12px;margin:0 0 10px;box-shadow:var(--shadow)}
article.noticia h3{margin:0 0 5px;font-size:1.08rem;line-height:1.32;letter-spacing:-.01em;font-weight:700}
article.noticia h3 a{color:inherit;text-decoration:none}
article.noticia h3 a:hover,article.noticia h3 a:focus{color:var(--accent);text-decoration:underline;text-underline-offset:2px}
article.noticia figure.foto{position:relative;height:0;padding-top:56.25%;margin:0 0 10px;border-radius:10px;overflow:hidden;background:var(--chip)}
article.noticia figure.foto img{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:cover}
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
:root{--sobe:#0b6b4f;--desce:#b3261e}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]){--sobe:#59d19e;--desce:#ff8a80}}
:root[data-tema="escuro"]{--sobe:#59d19e;--desce:#ff8a80}
.fecho{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px 11px;margin:14px 0 0;box-shadow:var(--shadow)}
.fecho h2{display:flex;align-items:baseline;gap:8px;margin:0 0 8px;font-size:.84rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
.fecho h2 small{font-size:.72rem;color:var(--muted);font-weight:600;letter-spacing:0;text-transform:none}
.fecho .indices{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.fecho .indice{display:flex;flex-direction:column;gap:1px;min-width:0}
.fecho .indice span{font-size:.72rem;color:var(--muted);font-weight:600}
.fecho .indice strong{font-size:.98rem;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.fecho .indice em{font-style:normal;font-size:.78rem;font-weight:700;font-variant-numeric:tabular-nums}
.fecho .indice em.sobe{color:var(--sobe)}
.fecho .indice em.desce{color:var(--desce)}
.filtros{display:flex;gap:6px;overflow-x:auto;padding:0 16px 8px;max-width:680px;margin:0 auto;scrollbar-width:none}
.filtros::-webkit-scrollbar{display:none}
.filtros button{flex:none;padding:6px 13px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--text);font-size:.82rem;font-weight:600;cursor:pointer}
.filtros button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.barra{display:flex;flex-wrap:wrap;align-items:center;gap:6px;max-width:680px;margin:0 auto;padding:0 16px 8px}
.barra button{flex:none;padding:5px 11px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--text);font-size:.78rem;font-weight:600;cursor:pointer}
.barra button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.barra .por-ler{margin-left:auto;font-size:.78rem;color:var(--muted);font-weight:600}
article.noticia .setor{background:var(--chip);color:var(--text);font-weight:600;padding:2px 7px;border-radius:999px;font-size:.72rem}
article.noticia .lida-tag{display:none;background:var(--chip);color:var(--muted);font-weight:600;padding:2px 7px;border-radius:999px;font-size:.72rem}
article.noticia.lida{opacity:.55}
article.noticia.lida .lida-tag{display:inline}
article.noticia .guardar{margin-left:auto;background:none;border:0;color:var(--muted);font-size:.74rem;font-weight:600;cursor:pointer;padding:2px 0}
article.noticia .guardar[aria-pressed="true"]{color:var(--accent)}
article.noticia[hidden],section.tema[hidden],nav.temas a[hidden],.filtros button[hidden]{display:none}
.resumo-dia{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px 10px;margin:10px 0 0;box-shadow:var(--shadow)}
.resumo-dia h2{margin:0 0 6px;font-size:.84rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
.resumo-dia ul{margin:0;padding:0 0 0 18px}
.resumo-dia li{margin:0 0 5px;font-size:.9rem;line-height:1.4}
.resumo-dia li:last-child{margin-bottom:0}
.resumo-dia li strong{color:var(--muted);font-size:.78rem;font-weight:700}
.resumo-dia a{color:var(--text);text-decoration:none}
.resumo-dia a:hover,.resumo-dia a:focus{color:var(--accent);text-decoration:underline}
section.destaques article.noticia{border-color:var(--accent)}
.fecho.port .indices{grid-template-columns:repeat(2,1fr)}
.port-grid .indice span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.calendario,.fim-semana,.temas-semana{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px 10px;margin:10px 0 0;box-shadow:var(--shadow)}
.calendario h2,.fim-semana h2,.temas-semana h2{margin:0 0 6px;font-size:.84rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
.calendario ul,.fim-semana ul{list-style:none;margin:0;padding:0}
.calendario li,.fim-semana li{margin:0 0 5px;font-size:.88rem;line-height:1.4}
.calendario time{color:var(--muted);font-weight:600;font-size:.8rem;margin-right:4px}
.evt{font-size:.68rem;font-weight:700;padding:1px 6px;border-radius:999px;background:var(--chip);color:var(--muted);margin-right:4px}
.evt-resultado{background:var(--accent-soft);color:var(--accent)}
.nota-calc{margin:6px 0 0;font-size:.72rem;color:var(--muted)}
.temas-semana p{margin:0;font-size:.9rem;line-height:1.45}
.semana-fecho{margin:0 0 8px;font-size:.9rem}
.semana-fecho em,.fim-semana em{font-style:normal;font-weight:700}
.semana-fecho em.sobe,.fim-semana em.sobe{color:var(--sobe)}
.semana-fecho em.desce,.fim-semana em.desce{color:var(--desce)}
.porque{margin:0 0 8px;padding:7px 9px;border-radius:8px;background:var(--accent-soft);font-size:.86rem;line-height:1.4}
.porque strong{color:var(--accent)}
.radar{font-size:.7rem;font-weight:700;padding:2px 7px;border-radius:999px;background:var(--chip);color:var(--muted)}
.radar-sobe{background:var(--accent-soft);color:var(--sobe)}
.radar-desce{background:var(--chip);color:var(--desce)}
.radar-max{background:var(--accent-soft);color:var(--accent)}
.ticker{background:var(--accent-soft);color:var(--accent);border:0;font-size:.72rem;font-weight:700;padding:2px 7px;border-radius:999px;cursor:pointer;font-family:inherit}
.cotacao{color:var(--accent);font-size:.72rem;font-weight:600;text-decoration:none}
.filtros-empresa button[data-empresa=""]{opacity:.9}
body.essencial article.noticia figure.foto,body.essencial article.noticia p.resumo,body.essencial article.noticia .setor,body.essencial article.noticia .outras,body.essencial article.noticia .radar,body.essencial .porque,body.essencial article.noticia .lida-tag,body.essencial .tom,body.essencial .mov-fortes,body.essencial .dv-plan,body.essencial .glossario{display:none}
""" + CSS_EXTRA + CARTEIRA_CSS

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b6b4f'/%3E%3Cpath d='M14 42l10-12 9 7 14-19' fill='none' stroke='%23fff' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"
