"""Aba Carteira: importa o Excel da XTB e mostra um painel completo de investimento.

Tudo corre no telemóvel (HTML/JS estático). Os dados ficam no localStorage; não há servidor.
"""
from __future__ import annotations

from carteira_js1 import CAR_JS1
from carteira_js2 import CAR_JS2
from carteira_js3 import CAR_JS3
from carteira_js4 import CAR_JS4
from carteira_js5 import CAR_JS5

CARTEIRA_JS = CAR_JS1 + "\n" + CAR_JS2 + "\n" + CAR_JS3 + "\n" + CAR_JS4 + "\n" + CAR_JS5

CARTEIRA_HTML = """
<section id="vista-carteira" hidden aria-label="Carteira">
<div class="car-topo">
  <div class="car-topo-t">
    <h2>Carteira</h2>
    <p class="car-sub" id="car-sub">Ainda sem dados. Importa o relatório Excel da XTB.</p>
  </div>
  <label class="car-btn car-btn-imp">Importar XTB<input type="file" id="car-file" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" hidden></label>
</div>
<div id="car-msg" class="car-msg" hidden></div>
<div id="car-conf" class="car-conf" hidden></div>
<div id="car-subnav" class="car-subnav" role="tablist" aria-label="Secções da carteira" hidden>
  <button type="button" data-car-tab="resumo" aria-pressed="true">Resumo</button>
  <button type="button" data-car-tab="posicoes" aria-pressed="false">Posições</button>
  <button type="button" data-car-tab="rendimento" aria-pressed="false">Rendimento</button>
  <button type="button" data-car-tab="evolucao" aria-pressed="false">Evolução</button>
  <button type="button" data-car-tab="planeamento" aria-pressed="false">Planeamento</button>
  <button type="button" data-car-tab="impostos" aria-pressed="false">Impostos</button>
  <button type="button" data-car-tab="movimentos" aria-pressed="false">Movimentos</button>
  <button type="button" data-car-tab="dados" aria-pressed="false">Dados</button>
</div>
<div id="car-pane-resumo" class="car-pane"></div>
<div id="car-pane-posicoes" class="car-pane" hidden></div>
<div id="car-pane-rendimento" class="car-pane" hidden></div>
<div id="car-pane-evolucao" class="car-pane" hidden></div>
<div id="car-pane-planeamento" class="car-pane" hidden></div>
<div id="car-pane-impostos" class="car-pane" hidden></div>
<div id="car-pane-movimentos" class="car-pane" hidden></div>
<div id="car-pane-dados" class="car-pane" hidden></div>
</section>
"""

CARTEIRA_CSS = """
body.ver-carteira nav.temas,body.ver-carteira .filtros,body.ver-carteira .barra{display:none}
#vista-carteira{margin-top:10px}
#vista-carteira [hidden]{display:none!important}
.car-topo{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;flex-wrap:wrap}
.car-topo-t{flex:1 1 180px;min-width:0}
.car-topo h2{margin:0 0 2px;font-size:1.05rem}
.car-sub{margin:0;color:var(--muted);font-size:.8rem;line-height:1.35;word-break:break-word}
.car-btn{display:inline-flex;align-items:center;justify-content:center;gap:4px;font:inherit;font-size:.8rem;font-weight:700;padding:8px 13px;border-radius:10px;border:1px solid var(--accent);background:var(--accent);color:#fff;cursor:pointer;line-height:1.2;text-align:center}
.car-btn-sec{background:var(--card);color:var(--accent)}
.car-btn-perigo{background:var(--card);color:var(--desce);border-color:var(--desce)}
.car-btn-imp{flex:none;margin-top:2px}
.car-msg{margin:8px 0 0;padding:8px 11px;border-radius:10px;background:var(--accent-soft);color:var(--accent);font-size:.84rem;font-weight:600;line-height:1.4}
.car-msg.mau{background:var(--chip);color:var(--desce)}
.car-conf{margin:8px 0 0}
.car-conf-in{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 11px;box-shadow:var(--shadow)}
.car-conf-t{display:inline-block;font-size:.72rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--accent);margin-bottom:3px}
.car-conf-t.mau{color:var(--desce)}
.car-checks{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.car-check{display:flex;gap:7px;align-items:flex-start;font-size:.8rem;line-height:1.3}
.car-check span{flex:none;width:16px;height:16px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:.68rem;font-weight:800;background:var(--accent-soft);color:var(--accent);margin-top:1px}
.car-check.mau span{background:var(--chip);color:var(--desce)}
.car-check.pend span{background:var(--chip);color:var(--muted)}
.car-check div{min-width:0;flex:1}
.car-check strong{display:block;font-weight:700;font-size:.78rem}
.car-check small{display:block;color:var(--muted);font-size:.74rem;font-variant-numeric:tabular-nums;word-break:break-word}
.car-subnav{display:flex;gap:6px;overflow-x:auto;padding:10px 0 2px;scrollbar-width:none}
.car-subnav::-webkit-scrollbar{display:none}
.car-subnav button{flex:none;font:inherit;font-size:.78rem;font-weight:700;padding:6px 11px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--muted);cursor:pointer;white-space:nowrap}
.car-subnav button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.car-pane{margin-top:8px}
.car-card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 13px;margin:0 0 10px;box-shadow:var(--shadow);min-width:0}
.car-card h3{margin:0 0 8px;font-size:.86rem;letter-spacing:.05em;text-transform:uppercase;color:var(--accent);font-weight:800}
.car-card h4{margin:0 0 5px;font-size:.76rem;letter-spacing:.03em;text-transform:uppercase;color:var(--muted);font-weight:800}
.car-nota{margin:6px 0 0;font-size:.75rem;color:var(--muted);line-height:1.42}
.car-sub2{margin:0 0 8px;font-size:.82rem;color:var(--muted);line-height:1.4}
.car-rot{display:block;font-size:.68rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:800;line-height:1.25}
.sobe{color:var(--sobe)}
.desce{color:var(--desce)}
.car-hero{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 15px 12px;margin:0 0 10px;box-shadow:var(--shadow)}
.car-total{display:block;font-size:2rem;font-weight:800;letter-spacing:-.02em;line-height:1.1;margin:2px 0 3px;font-variant-numeric:tabular-nums}
.car-hero-sub{margin:0;font-size:.84rem;color:var(--muted)}
.car-hero-ganho{margin:6px 0 0;font-size:.88rem;font-weight:700}
.car-alertas{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:12px;padding:9px 12px;margin:0 0 10px}
.car-alertas p{margin:0 0 6px;font-size:.82rem;line-height:1.42}
.car-alertas p:last-child{margin-bottom:0}
.car-grelha{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 10px}
.car-stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 10px;min-width:0;box-shadow:var(--shadow)}
.car-stat strong{display:block;font-size:1rem;font-weight:800;letter-spacing:-.01em;line-height:1.25;font-variant-numeric:tabular-nums;word-break:break-word}
.car-stat small{display:block;margin-top:2px;font-size:.68rem;color:var(--muted);line-height:1.32}
.car-donut{position:relative;width:min(100%,250px);margin:2px auto 4px}
.car-donut svg{display:block;width:100%;height:auto}
.car-donut-c{position:absolute;inset:17%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;pointer-events:none;line-height:1.15;padding:0 4px}
.car-donut-c span{font-size:.68rem;font-weight:700;color:var(--text);max-width:95%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.car-donut-c strong{margin-top:3px;font-size:clamp(.9rem,4vw,1.15rem);font-weight:800;white-space:nowrap;font-variant-numeric:tabular-nums}
.car-donut-c em{margin-top:2px;font-style:normal;font-size:.72rem;font-weight:700;color:var(--muted)}
.car-lista{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:1px}
.car-lista li{display:grid;grid-template-columns:10px minmax(0,1fr) auto 50px;gap:7px;align-items:center;padding:6px 5px;border-radius:8px;font-size:.82rem;cursor:pointer}
.car-lista li.sel{background:var(--accent-soft)}
.car-ponto{width:10px;height:10px;border-radius:50%;flex:none}
.car-lnome{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600}
.car-lval{font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}
.car-lpct{font-variant-numeric:tabular-nums;font-weight:700;color:var(--muted);text-align:right}
.car-lista li.sel .car-lpct{color:var(--accent)}
.car-pos{list-style:none;margin:0 0 8px;padding:0}
.car-pos li{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid var(--line)}
.car-pos li:last-child{border-bottom:0}
.car-pos-nome{min-width:0}
.car-pos-nome strong{display:block;font-size:.88rem}
.car-pos-nome small{display:block;color:var(--muted);font-size:.72rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.car-pos-val{text-align:right;flex:none}
.car-pos-val strong{display:block;font-size:.88rem;font-variant-numeric:tabular-nums}
.car-pos-val small{display:block;color:var(--muted);font-size:.72rem;font-variant-numeric:tabular-nums}
.car-pos-val em{font-style:normal;font-weight:700}
.car-atalhos{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.car-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 -2px}
table.car-tab{width:100%;border-collapse:collapse;font-size:.8rem;min-width:100%}
table.car-tab th{text-align:right;font-size:.64rem;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);font-weight:800;padding:4px 6px;white-space:nowrap;border-bottom:1px solid var(--line)}
table.car-tab th:first-child,table.car-tab td:first-child{text-align:left}
table.car-tab td{text-align:right;padding:6px 6px;border-bottom:1px solid var(--line);white-space:nowrap;font-variant-numeric:tabular-nums;vertical-align:top}
table.car-tab tr:last-child td{border-bottom:0}
table.car-tab tfoot td{font-weight:800;border-top:1px solid var(--line)}
table.car-tab td small{display:block;font-size:.66rem;color:var(--muted);font-weight:600;max-width:170px;white-space:normal;line-height:1.25;text-align:left;margin-top:1px}
table.car-tab td:first-child small{text-align:left}
table.car-tab td strong{font-weight:700}
.car-duplo{display:grid;grid-template-columns:1fr;gap:10px}
@media(min-width:560px){.car-duplo{grid-template-columns:1fr 1fr}}
.car-hlista{display:flex;flex-direction:column;gap:6px}
.car-htopo{display:flex;justify-content:space-between;gap:6px;font-size:.76rem;margin-bottom:2px}
.car-htopo span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}
.car-htopo strong{flex:none;font-weight:700;font-variant-numeric:tabular-nums;color:var(--muted)}
.car-htrilho{height:7px;border-radius:4px;background:var(--chip);overflow:hidden}
.car-htrilho span{display:block;height:100%;border-radius:4px}
.car-inline{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 7px;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:6px 9px}
.car-inline span{font-size:.8rem;font-weight:600;min-width:0}
.car-inline input{flex:0 0 104px;width:104px;height:36px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--text);font:inherit;font-size:16px;font-weight:700;text-align:right;padding:0 7px;font-variant-numeric:tabular-nums;min-width:0}
.car-inline input:focus,table.car-tab input:focus{outline:2px solid var(--accent);outline-offset:0;border-color:var(--accent)}
.car-prog{height:9px;border-radius:5px;background:var(--chip);overflow:hidden;margin:8px 0 2px}
.car-prog span{display:block;height:100%;border-radius:5px;background:var(--accent)}
.car-ok{margin:8px 0 0;font-size:.82rem;color:var(--sobe);font-weight:700}
.car-cal{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px}
@media(min-width:560px){.car-cal{grid-template-columns:repeat(6,minmax(0,1fr))}}
.car-cal-m{background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:6px 4px;text-align:center;min-width:0}
.car-cal-m span{display:block;font-size:.66rem;color:var(--muted);font-weight:800;text-transform:uppercase}
.car-cal-m strong{display:block;font-size:.78rem;font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.car-cal-m small{display:block;font-size:.6rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.car-cal-m.vazio strong{color:var(--muted);font-weight:600}
.car-heat{display:flex;flex-direction:column;gap:3px;overflow-x:auto}
.car-heat-row{display:grid;grid-template-columns:34px repeat(12,minmax(0,1fr)) 52px;gap:3px;align-items:center}
.car-heat-head span{font-size:.6rem;color:var(--muted);font-weight:800;text-align:center}
.car-heat-row>span:last-child{text-align:right}
.car-heat-ano{font-size:.7rem;font-weight:700;color:var(--muted)}
.car-heat-c{height:20px;border-radius:4px;background:var(--chip);display:block;overflow:hidden}
.car-heat-c i{display:block;height:100%;width:100%;background:var(--accent)}
.car-heat-tot{font-size:.66rem;font-weight:700;font-variant-numeric:tabular-nums;color:var(--muted)}
.car-svg{display:block;width:100%;height:auto;overflow:visible;margin:4px 0 2px}
.car-legenda{display:flex;flex-wrap:wrap;gap:10px;margin:2px 0 0;font-size:.72rem;color:var(--muted)}
.car-legenda span{display:inline-flex;align-items:center;gap:5px}
.car-legenda i{display:inline-block;width:14px;height:3px;border-radius:2px;background:var(--accent)}
.car-legenda i.tracejado{background:none;border-top:2px dashed var(--muted);height:0}
.car-snaps{list-style:none;margin:0;padding:0}
.car-snaps li{display:flex;justify-content:space-between;gap:8px;padding:5px 0;border-bottom:1px solid var(--line);font-size:.82rem}
.car-snaps li:last-child{border-bottom:0}
.car-snaps strong{font-variant-numeric:tabular-nums}
.car-kv{list-style:none;margin:0;padding:0}
.car-kv li{display:flex;justify-content:space-between;gap:8px;padding:5px 0;border-bottom:1px solid var(--line);font-size:.8rem}
.car-kv li:last-child{border-bottom:0}
.car-kv span{color:var(--muted);flex:none}
.car-kv strong{font-weight:700;text-align:right;word-break:break-word;min-width:0}
.car-acoes{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 10px}
.car-chips{display:flex;gap:5px;overflow-x:auto;padding:0 0 8px;scrollbar-width:none}
.car-chips::-webkit-scrollbar{display:none}
.car-chips button{flex:none;font:inherit;font-size:.74rem;font-weight:700;padding:5px 10px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--muted);cursor:pointer;white-space:nowrap}
.car-chips button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.car-simgrid{display:grid;grid-template-columns:1fr;gap:0 10px}
@media(min-width:560px){.car-simgrid{grid-template-columns:1fr 1fr}}
table.car-tab input.car-obj{width:66px;height:32px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--text);font:inherit;font-size:16px;font-weight:700;text-align:right;padding:0 5px}
.car-vazio{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 15px;box-shadow:var(--shadow);font-size:.9rem;line-height:1.5}
.car-vazio h3{margin:0 0 6px;font-size:1rem}
.car-vazio ol{margin:0 0 8px;padding-left:19px}
.car-vazio li{margin-bottom:5px}
.car-vazio p{margin:0 0 6px}
@media(max-width:360px){.car-grelha{gap:6px}.car-stat{padding:8px 8px}.car-stat strong{font-size:.9rem}.car-total{font-size:1.7rem}}
"""
