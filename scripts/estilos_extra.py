"""CSS dos blocos novos: movimentos fortes, dividendos, tom, glossário."""
CSS_EXTRA = """
.calendario .est{display:block;color:var(--muted);font-size:.76rem}
.mov-fortes{background:var(--card);border:1px solid var(--accent);border-radius:14px;padding:11px 14px 9px;margin:10px 0 0;box-shadow:var(--shadow)}
.mov-fortes h2{margin:0 0 6px;font-size:.84rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);font-weight:800}
.mov-fortes ul{list-style:none;margin:0;padding:0}
.mov-fortes li{margin:0 0 6px;font-size:.88rem;line-height:1.4}
.mov-fortes li:last-child{margin-bottom:0}
.mov-fortes em{font-style:normal;font-weight:700}
.mov-fortes em.sobe{color:var(--sobe)}
.mov-fortes em.desce{color:var(--desce)}
.mov-fortes a{color:var(--text);text-decoration:none}
.mov-fortes a:hover{color:var(--accent);text-decoration:underline}
.mv-tick{background:var(--accent-soft);color:var(--accent);font-weight:700;font-size:.72rem;padding:2px 7px;border-radius:999px}
.tom{font-size:.68rem;font-weight:700;padding:2px 7px;border-radius:999px;background:var(--chip)}
.tom-pos,.tons .tom-pos{color:var(--sobe)}
.tom-neg,.tons .tom-neg{color:var(--desce)}
.tom-neutro{color:var(--muted)}
.tons{margin:0 0 8px;font-size:.84rem;line-height:1.6}
.termo{display:inline;background:none;border:0;padding:0;margin:0;font:inherit;color:inherit;text-decoration:underline dotted var(--accent);text-underline-offset:2px;cursor:pointer}
.glossario{margin-top:18px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px;font-size:.86rem}
.glossario summary{cursor:pointer;font-weight:700;color:var(--accent)}
.glossario dl{margin:8px 0 0}
.glossario dt{font-weight:700;margin-top:6px}
.glossario dd{margin:0;color:var(--muted)}
.gloss-dica{margin:6px 0 0;font-size:.78rem;color:var(--muted)}
.termo-sheet{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--card);color:var(--text);border-top:2px solid var(--accent);border-radius:16px 16px 0 0;padding:16px 18px 22px;box-shadow:0 -6px 24px rgba(0,0,0,.25);max-width:680px;margin:0 auto;font-size:.92rem;line-height:1.45}
.termo-sheet strong{display:block;color:var(--accent);font-size:1rem;margin-bottom:4px;text-transform:capitalize}
.termo-sheet p{margin:0}
.termo-fechar{position:absolute;top:8px;right:12px;background:none;border:0;color:var(--muted);font-size:1.4rem;cursor:pointer;line-height:1}
.dv-plan{background:#0d1117;color:#e9ecee;border:1px solid #232a31;border-radius:16px;padding:12px 12px 10px;margin:12px 0 0;box-shadow:var(--shadow)}
.dv-topo{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:6px;padding:0 2px}
.dv-topo h2{margin:0;font-size:.9rem;letter-spacing:.02em;color:#fff;font-weight:800}
.dv-sub{font-size:.7rem;color:#9aa4ab}
.dv-scroll{overflow-x:auto;scrollbar-width:none}
.dv-scroll::-webkit-scrollbar{display:none}
.dv-grelha{position:relative;display:grid;grid-template-columns:repeat(12,minmax(52px,1fr));gap:2px;min-width:640px;padding-bottom:2px}
.dv-grelha:before{content:"";position:absolute;left:0;right:0;top:78px;border-top:1px dashed #3a444d;pointer-events:none}
.dv-mes{background:none;border:0;color:inherit;font:inherit;padding:0 2px 4px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:4px}
.dv-plot{height:96px;width:100%;display:flex;align-items:flex-end;justify-content:center}
.dv-bar{display:block;width:14px;border-radius:2px 2px 0 0;background:repeating-linear-gradient(135deg,#2f6fed 0 3px,#1d3f9e 3px 6px)}
.dv-bar.dv-cheia{background:repeating-linear-gradient(135deg,#4f8dff 0 3px,#2a55c9 3px 6px)}
.dv-nome{font-size:.7rem;color:#9aa4ab;text-transform:lowercase}
.dv-logos{display:flex;flex-wrap:wrap;gap:2px;justify-content:center;min-height:26px;max-width:52px}
.dv-logo{width:24px;height:24px;border-radius:50%;background:#1b2229;display:inline-flex;align-items:center;justify-content:center;overflow:hidden;font-size:.64rem;font-weight:800;color:#fff}
.dv-logo img{width:18px;height:18px;object-fit:contain;display:block}
.dv-letra{background:var(--c,#2f6fed)}
.dv-nota{margin:8px 2px 0;font-size:.7rem;color:#7d8790;line-height:1.4}

.vistas{display:flex;gap:6px;padding:8px 14px 0;max-width:680px;margin:0 auto;overflow-x:auto;scrollbar-width:none}
.vistas::-webkit-scrollbar{display:none}
.vistas button{flex:1 0 auto;font:inherit;font-size:.8rem;font-weight:700;padding:8px 8px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--muted);cursor:pointer;white-space:nowrap}
.vistas button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
body.ver-portfolio nav.temas,body.ver-portfolio .filtros,body.ver-portfolio .barra,body.ver-simulador nav.temas,body.ver-simulador .filtros,body.ver-simulador .barra{display:none}
.port-topo{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.port-topo h2{margin:0}
.ver-port{font:inherit;font-size:.78rem;font-weight:700;background:var(--accent-soft);color:var(--accent);border:1px solid var(--accent);border-radius:999px;padding:5px 12px;cursor:pointer}
#vista-portfolio{margin-top:10px}
.pf-topo h2{margin:0 0 2px;font-size:1.05rem}
.pf-sub{margin:0 0 10px;color:var(--muted);font-size:.8rem}
.pf-grelha{display:grid;gap:10px;grid-template-columns:1fr}
@media(min-width:560px){.pf-grelha{grid-template-columns:1fr 1fr}}
.pcartao{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;box-shadow:var(--shadow)}
.pcab{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.pcab h3{margin:0;font-size:.98rem;line-height:1.2}
.ptick{font-size:.74rem;color:var(--muted);font-weight:700}
.pdados{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}
.plabel{display:block;font-size:.68rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:700;margin-bottom:2px}
.pdados strong{font-size:1rem}
.pdados em{font-style:normal;font-weight:700;font-size:.8rem;margin-left:4px}
.pdados em.sobe{color:var(--sobe)}
.pdados em.desce{color:var(--desce)}
.pdiv{font-size:.88rem;font-weight:600}
.pnot{margin:0 0 8px;font-size:.84rem;line-height:1.4}
.pnot a{color:var(--text);text-decoration:none;font-weight:600}
.pnot a:hover{color:var(--accent);text-decoration:underline}
.pf-sem{color:var(--muted)}
.pcot{display:inline-block;font-size:.78rem;font-weight:700;color:var(--accent);text-decoration:none}

#vista-simulador{margin-top:10px}
.sim-topo h2{margin:0 0 2px;font-size:1.05rem}
.sim-sub{margin:0;color:var(--muted);font-size:.8rem;line-height:1.4}
.sim-entradas{display:grid;gap:8px;grid-template-columns:1fr;margin-top:12px}
.sim-in{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:7px 9px;box-shadow:var(--shadow);min-width:0}
.sim-in:focus-within{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-soft)}
.sim-in .dv-logo{flex:0 0 auto;width:26px;height:26px}
.sim-in .dv-logo img{width:18px;height:18px}
.sim-in-nome{flex:1 1 auto;min-width:0;line-height:1.2;cursor:text}
.sim-in-nome strong{display:block;font-size:.86rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sim-in-nome small{display:block;color:var(--muted);font-size:.68rem;font-weight:700}
.sim-campo{flex:0 0 112px;display:flex;align-items:center;gap:2px;height:38px;padding:0 7px;border:1px solid var(--line);border-radius:9px;background:var(--bg)}
.sim-campo span{flex:none;color:var(--muted);font-size:.78rem;font-weight:700}
.sim-campo input{flex:1 1 auto;width:100%;min-width:0;height:100%;border:0;outline:0;background:none;color:var(--text);font:inherit;font-size:16px;font-weight:700;text-align:right;padding:0 0 0 3px;font-variant-numeric:tabular-nums;border-radius:0}
.sim-resultado{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 12px 12px;margin-top:10px;box-shadow:var(--shadow)}
.sim-grafico-col{display:flex;flex-direction:column;align-items:center}
.sim-grafico{position:relative;width:min(100%,280px);margin:0 auto}
.sim-svg{display:block;width:100%;height:auto;overflow:visible}
.sim-trilho{fill:none;stroke:var(--line);stroke-width:12}
.sim-arco{fill:none;stroke-width:12;transition:opacity .15s,stroke-width .15s;cursor:pointer}
.sim-hit{fill:none;stroke:rgba(0,0,0,0);stroke-width:34;cursor:pointer}
.sim-seg.sel .sim-arco,.sim-seg:focus .sim-arco{stroke-width:16}
.sim-svg.tem-sel .sim-seg:not(.sel) .sim-arco{opacity:.28}
.sim-seg:focus{outline:none}
.sim-centro{position:absolute;inset:15%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;pointer-events:none;line-height:1.15;padding:0 4px}
.sim-centro-rotulo{font-size:.72rem;font-weight:700;color:var(--text)}
.sim-centro-valor{margin-top:4px;font-size:clamp(1rem,4.4vw,1.32rem);font-weight:800;letter-spacing:-.01em;white-space:nowrap;font-variant-numeric:tabular-nums;color:var(--text)}
.sim-dica{margin:8px 0 0;text-align:center;font-size:.75rem;line-height:1.35;color:var(--muted);min-height:1.1em}
.sim-voltar{margin-top:6px;border:1px solid var(--line);background:var(--card);color:var(--accent);font:inherit;font-size:.76rem;font-weight:700;padding:5px 12px;border-radius:999px;cursor:pointer}
.sim-dist{margin-top:10px;min-width:0}
.sim-dist-topo{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin:0 2px 4px}
.sim-dist-topo h3{margin:0;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:800}
.sim-dist-topo span{font-size:.7rem;color:var(--muted)}
.sim-lista{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:1px}
.sim-item{display:grid;grid-template-columns:10px minmax(0,1fr) auto 48px;align-items:center;gap:7px;padding:6px 6px;border-radius:8px;font-size:.82rem;cursor:pointer}
.sim-item .sim-ponto{width:10px;height:10px;border-radius:50%;background:var(--c)}
.sim-item .sim-nome{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600;color:var(--text)}
.sim-item .sim-nome small{margin-left:4px;color:var(--muted);font-size:.67rem;font-weight:700}
.sim-item .sim-valor{font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap;text-align:right;color:var(--text)}
.sim-item .sim-pct{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap;text-align:right;color:var(--muted)}
.sim-item.sel{background:var(--accent-soft)}
.sim-item.sel .sim-pct{color:var(--accent)}
.sim-item.zero{opacity:.45;cursor:default}
@media(min-width:620px){
 .sim-entradas{grid-template-columns:1fr 1fr}
 .sim-resultado{display:grid;grid-template-columns:minmax(210px,240px) minmax(0,1fr);gap:16px;align-items:center;padding:16px 16px 14px}
 .sim-dist{margin-top:0}
}
"""
