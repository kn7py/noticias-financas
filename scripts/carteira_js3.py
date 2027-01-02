"""Carteira (parte 3): formatação, gráficos e vistas Resumo, Posições, Rendimento e Evolução."""
from __future__ import annotations

CAR_JS3 = r'''
(function(NS){
'use strict';

NS.UI={tab:'resumo', sel:null, txF:'todos', txLim:80};
var CORES=['#2c55e6','#3474f2','#3592f0','#2aaef0','#28c4de','#45d4bf','#66d99a','#8bcf6e','#c7c94e','#f0b84a','#e88b4e','#d76a6a'];
NS.cor=function(i){ return CORES[i%CORES.length]; };
var MESES=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
function pad2(n){ return (n<10?'0':'')+n; }

NS.esc=function(s){ return String(s===null||s===undefined?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); };
NS.eur=function(v,c){ if(v===null||v===undefined||!isFinite(v)) return '—'; var neg=v<0, n=Math.abs(v).toFixed(c===undefined?2:c).split('.'); n[0]=n[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.'); return (neg?'−':'')+'€ '+n.join(','); };
NS.eurS=function(v,c){ if(v===null||v===undefined||!isFinite(v)) return '—'; return (v>0?'+':'')+NS.eur(v,c); };
NS.pct=function(v,c){ if(v===null||v===undefined||!isFinite(v)) return '—'; return (v>0?'+':'')+(v*100).toFixed(c===undefined?1:c).replace('.',',')+'%'; };
NS.pctAbs=function(v,c){ if(v===null||v===undefined||!isFinite(v)) return '—'; return (v*100).toFixed(c===undefined?1:c).replace('.',',')+'%'; };
NS.numF=function(v,c){ if(v===null||v===undefined||!isFinite(v)) return '—'; return v.toFixed(c===undefined?2:c).replace('.',','); };
NS.dataPt=function(ms){ if(!ms) return '—'; var d=new Date(ms); return pad2(d.getUTCDate())+'/'+pad2(d.getUTCMonth()+1)+'/'+d.getUTCFullYear(); };
NS.dataHora=function(ms){ if(!ms) return '—'; var d=new Date(ms); return NS.dataPt(ms)+' '+pad2(d.getUTCHours())+':'+pad2(d.getUTCMinutes()); };
NS.mesAno=function(ms){ var d=new Date(ms); return MESES[d.getUTCMonth()]+'/'+String(d.getUTCFullYear()).slice(2); };
NS.mesAnoYm=function(ym){ var p=String(ym).split('-'); return MESES[Math.max(0,Math.min(11,(parseInt(p[1],10)||1)-1))]+'/'+String(p[0]).slice(2); };
NS.catLabel={compra:'Compra', venda:'Venda', dividendo:'Dividendo', imposto:'Imposto', deposito:'Depósito', levantamento:'Levantamento', juro:'Juros', impostoJuro:'Imposto s/ juros', taxa:'Taxa', outro:'Outro'};
function classe(v){ return v>0?'sobe':(v<0?'desce':''); }

/* ---------- gráfico circular ---------- */
NS.donut=function(items, sel, total){
 var n=items.length, i, soma=0;
 for(i=0;i<n;i++) soma+=items[i].valor;
 var raio=92, cx=120, cy=120, gap=2.2, disp=360-n*gap, cursor=gap/2;
 var svg='<svg viewBox="0 0 240 240" role="img" aria-label="Distribuição da carteira">';
 if(soma<=0 || !n){ svg+='<circle cx="120" cy="120" r="92" fill="none" stroke="var(--line)" stroke-width="12"></circle>'; }
 else if(n===1){
  svg+='<circle cx="120" cy="120" r="92" fill="none" stroke="'+CORES[0]+'" stroke-width="12"></circle>';
 } else {
  for(i=0;i<n;i++){
   var sweep=items[i].valor/soma*disp;
   function pt(deg){ var a=(deg-90)*Math.PI/180; return [cx+raio*Math.cos(a), cy+raio*Math.sin(a)]; }
   var p1=pt(cursor), p2=pt(cursor+sweep);
   var d='M'+p1[0].toFixed(2)+' '+p1[1].toFixed(2)+'A'+raio+' '+raio+' 0 '+(sweep>180?1:0)+' 1 '+p2[0].toFixed(2)+' '+p2[1].toFixed(2);
   svg+='<path d="'+d+'" fill="none" stroke="'+NS.cor(i)+'" stroke-width="'+(sel===i?16:12)+'" stroke-linecap="butt" opacity="'+(sel!==null && sel!==i?0.3:1)+'" data-car-slice="'+i+'" style="cursor:pointer"><title>'+NS.esc(items[i].label+': '+NS.eur(items[i].valor)+' ('+NS.pctAbs(items[i].pct)+')')+'</title></path>';
   cursor+=sweep+gap;
  }
 }
 svg+='</svg>';
 var rot='Total', val=NS.eur(total), sub='';
 if(sel!==null && items[sel]){ rot=items[sel].label; val=NS.eur(items[sel].valor); sub=NS.pctAbs(items[sel].pct); }
 return '<div class="car-donut">'+svg+'<div class="car-donut-c"><span>'+NS.esc(rot)+'</span><strong>'+val+'</strong>'+(sub?'<em>'+sub+'</em>':'')+'</div></div>';
};
NS.listaAloc=function(items, sel, unidade){
 unidade=unidade||'eur';
 var h='<ul class="car-lista">';
 for(var i=0;i<items.length;i++){
  var it=items[i], val=unidade==='pct'?NS.pctAbs(it.valor):NS.eur(it.valor);
  h+='<li data-car-slice="'+i+'" class="'+(sel===i?'sel':'')+'"><span class="car-ponto" style="background:'+NS.cor(i)+'"></span><span class="car-lnome">'+NS.esc(it.label)+'</span><span class="car-lval">'+(unidade==='pct'?'':val)+'</span><span class="car-lpct">'+NS.pctAbs(it.pct)+'</span></li>';
 }
 return h+'</ul>';
};
NS.barrasH=function(items, base){
 if(!items||!items.length) return '<p class="car-nota">Sem dados.</p>';
 var max=0, i; for(i=0;i<items.length;i++) if(items[i].pct>max) max=items[i].pct;
 var h='<div class="car-hlista">';
 for(i=0;i<items.length;i++){
  var it=items[i], w=max>0?it.pct/max*100:0;
  h+='<div class="car-hitem"><div class="car-htopo"><span>'+NS.esc(it.label)+'</span><strong>'+NS.pctAbs(it.pct)+(base?' · '+NS.eur(it.valor):'')+'</strong></div><div class="car-htrilho"><span style="width:'+w.toFixed(1)+'%;background:'+NS.cor(i)+'"></span></div></div>';
 }
 return h+'</div>';
};

/* ---------- gráfico de linhas ---------- */
function compacto(v){
 var a=Math.abs(v);
 if(a>=1000000) return (v/1000000).toFixed(1).replace('.',',')+'M';
 if(a>=1000) return (v/1000).toFixed(a>=10000?0:1).replace('.',',')+'k';
 return Math.round(v).toString();
}
NS.linha=function(pontos){
 if(!pontos || pontos.length<2) return '<p class="car-nota">Ainda não há meses suficientes para o gráfico.</p>';
 var W=340, H=176, L=40, R=8, T=10, B=22, i;
 var vals=[], invs=[];
 for(i=0;i<pontos.length;i++){ vals.push(pontos[i].valor); invs.push(pontos[i].investido); }
 var hi=Math.max.apply(null, vals.concat(invs)), lo=Math.min.apply(null, vals.concat(invs));
 if(lo>0) lo=0;
 if(hi<=lo) hi=lo+1;
 var span=hi-lo, hi2=hi+span*0.06; span=hi2-lo;
 function X(i){ return L+(W-L-R)*(pontos.length<=1?0.5:i/(pontos.length-1)); }
 function Y(v){ return T+(H-T-B)*(1-(v-lo)/span); }
 var s='<svg class="car-svg" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Evolução estimada da carteira">';
 for(i=0;i<3;i++){
  var vv=lo+span*i/2, yy=Y(vv);
  s+='<line x1="'+L+'" y1="'+yy.toFixed(1)+'" x2="'+(W-R)+'" y2="'+yy.toFixed(1)+'" stroke="var(--line)" stroke-width="1"></line>';
  s+='<text x="'+(L-4)+'" y="'+(yy+3).toFixed(1)+'" text-anchor="end" font-size="8" fill="var(--muted)">'+NS.esc(compacto(vv))+'</text>';
 }
 var dVal='', dInv='';
 for(i=0;i<pontos.length;i++){ dVal+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(vals[i]).toFixed(1); }
 for(i=0;i<pontos.length;i++){ dInv+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(invs[i]).toFixed(1); }
 s+='<path d="'+dVal+'L'+X(pontos.length-1).toFixed(1)+' '+(H-B)+'L'+X(0).toFixed(1)+' '+(H-B)+'Z" fill="var(--accent-soft)" opacity="0.7"></path>';
 s+='<path d="'+dVal+'" fill="none" stroke="var(--accent)" stroke-width="2.2" stroke-linejoin="round"></path>';
 s+='<path d="'+dInv+'" fill="none" stroke="var(--muted)" stroke-width="1.4" stroke-dasharray="4 3"></path>';
 s+='<circle cx="'+X(pontos.length-1).toFixed(1)+'" cy="'+Y(vals[pontos.length-1]).toFixed(1)+'" r="3" fill="var(--accent)"></circle>';
 var ids=[0, Math.floor((pontos.length-1)/2), pontos.length-1];
 for(i=0;i<ids.length;i++){
  var k=ids[i]; if(i>0 && k===ids[i-1]) continue;
  var anchor=i===0?'start':(i===ids.length-1?'end':'middle');
  s+='<text x="'+X(k).toFixed(1)+'" y="'+(H-6)+'" text-anchor="'+anchor+'" font-size="8" fill="var(--muted)">'+NS.esc(NS.mesAno(pontos[k].t))+'</text>';
 }
 return s+'</svg>';
};

/* ---------- gráfico de barras ---------- */
NS.barras=function(items){
 if(!items||!items.length) return '<p class="car-nota">Sem dividendos registados.</p>';
 var W=340, H=130, L=6, R=6, T=8, B=22, n=items.length, i;
 var maxP=0, minN=0;
 for(i=0;i<n;i++){ if(items[i].valor>maxP) maxP=items[i].valor; if(items[i].valor<minN) minN=items[i].valor; }
 if(maxP<=0 && minN>=0){ maxP=1; }
 var range=maxP-minN || 1, plotH=H-T-B;
 var baseY=T+plotH*(maxP/range);
 var bw=Math.min(20, (W-L-R)/n*0.62);
 var s='<svg class="car-svg" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Dividendos por mês">';
 s+='<line x1="'+L+'" y1="'+baseY.toFixed(1)+'" x2="'+(W-R)+'" y2="'+baseY.toFixed(1)+'" stroke="var(--line)" stroke-width="1"></line>';
 for(i=0;i<n;i++){
  var v=items[i].valor, x=L+(W-L-R)*(i+0.5)/n, hh=Math.abs(v)/range*plotH, y=v>=0?baseY-hh:baseY;
  s+='<rect x="'+(x-bw/2).toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+Math.max(1,hh).toFixed(1)+'" rx="2" fill="'+(v>=0?'var(--accent)':'var(--desce)')+'"><title>'+NS.esc(items[i].titulo||items[i].label)+': '+NS.esc(NS.eur(v))+'</title></rect>';
  if(n<=12 || i%2===0 || i===n-1){
   s+='<text x="'+x.toFixed(1)+'" y="'+(H-6)+'" text-anchor="middle" font-size="7.5" fill="var(--muted)">'+NS.esc(items[i].label)+'</text>';
  }
 }
 return s+'</svg>';
};

/* ---------- resumo ---------- */
function stat(rot, val, cls, sub){
 return '<div class="car-stat"><span class="car-rot">'+NS.esc(rot)+'</span><strong class="'+(cls||'')+'">'+val+'</strong>'+(sub?'<small>'+sub+'</small>':'')+'</div>';
}
function onboarding(){
 return '<div class="car-vazio">'
 +'<h3>Começa por importar o extrato da XTB</h3>'
 +'<ol><li>Na XTB, abre <strong>Histórico</strong> e exporta o relatório da conta em <strong>Excel (.xlsx)</strong>.</li>'
 +'<li>Toca em <strong>Importar XTB</strong> e escolhe esse ficheiro.</li>'
 +'<li>O programa lê as folhas <em>Cash Operations</em>, <em>Open Positions</em> e <em>Closed Positions</em>, confere os totais com os da XTB e mostra tudo neste telemóvel.</li></ol>'
 +'<p>Nada é enviado para a internet. Os dados ficam guardados apenas neste navegador (localStorage). Podes exportar um backup em JSON quando quiseres.</p>'
 +'<p class="car-nota">Funciona no iPhone com iOS 16.4 ou mais recente (Safari). No ecrã principal como app, o armazenamento é separado do Safari.</p>'
 +'</div>';
}
NS.pintaResumo=function(){
 var el=document.getElementById('car-pane-resumo'); if(!el) return;
 var S=NS.S, C=NS.C;
 if(!S){ el.innerHTML=onboarding(); return; }
 var items=C.aloc.posicoes, sel=NS.UI.sel;
 if(sel!==null && (!items[sel] || sel>=items.length)){ sel=null; NS.UI.sel=null; }
 var p=NS.pct(C.simples), gcl=classe(C.ganho);
 var hero='<div class="car-hero">'
  +'<span class="car-rot">Valor total da conta</span>'
  +'<strong class="car-total">'+NS.eur(C.total)+'</strong>'
  +'<p class="car-hero-sub">Caixa '+NS.eur(C.caixa)+' · Posições '+NS.eur(C.valorPos)+'</p>'
  +'<p class="car-hero-ganho '+gcl+'">'+NS.eurS(C.ganho)+' ('+p+' sobre o investido) desde o início</p>'
  +'<p class="car-nota">Extrato a '+NS.dataPt(S.dataRef)+' · conta '+NS.esc(S.conta||'—')+' · '+NS.esc(S.moeda||'EUR')+'</p>'
  +'</div>';
 var alertas=[];
 if(C.giftPL>0.01){
  alertas.push('Ações oferecidas: '+NS.eur(C.giftVenda)+' de ações Galp dadas como prémio entram como lucro na XTB. Já as separei; sem elas, o resultado fechado é '+NS.eurS(C.realAjust)+'.');
 }
 if(C.divImposto<-0.01){
  alertas.push('Retenção na fonte nos dividendos: '+NS.eur(C.divImposto)+'. A XTB reteve 30% em 2025 e início de 2026 e corrigiu depois para 15%. O valor líquido já inclui as correções.');
 }
 var ma=null; for(var i=0;i<C.pos.length;i++) if(!ma||C.pos[i].peso>ma.peso) ma=C.pos[i];
 if(ma && ma.peso>0.25) alertas.push('Concentração: '+ma.ticker+' vale '+NS.pctAbs(ma.peso)+' da carteira.');
 if(C.total>0 && C.caixa/C.total>0.15) alertas.push('Dinheiro parado: '+NS.pctAbs(C.caixa/C.total)+' da conta está em caixa ('+NS.eur(C.caixa)+').');
 var jurosTotal=C.jurosLiq;
 if(C.ttmLiq>0) alertas.push('Rendimento passivo dos últimos 12 meses: '+NS.eur(C.ttmLiq)+' ('+NS.eur(C.ttmLiq/12)+' por mês, em média).');
 var alH='';
 if(alertas.length){ alH='<div class="car-alertas">'+alertas.map(function(a){ return '<p>'+a+'</p>'; }).join('')+'</div>'; }
 var stats='<div class="car-grelha">'
  +stat('Investido (líquido)', NS.eur(C.netExt), '', 'Depósitos '+NS.eur(C.dep)+(C.lev?' · levantamentos '+NS.eur(C.lev):'')+(C.giftVenda?' · ofertas '+NS.eur(C.giftVenda):''))
  +stat('Ganho total', NS.eurS(C.ganho), gcl, 'Realizado '+NS.eurS(C.realAjust)+' · latente '+NS.eurS(C.latente))
  +stat('Rentabilidade simples', p, gcl, 'ganho ÷ dinheiro investido')
  +stat('XIRR (anual)', NS.pct(C.xirr), classe(C.xirr), 'retorno anual com o teu ritmo de depósitos')
  +stat('TWR anual', NS.pct(C.serie.twrAnual), classe(C.serie.twrAnual), 'retorno dos ativos, sem o efeito dos depósitos')
  +stat('Dividendos líquidos', NS.eur(C.divLiq), '', 'Bruto '+NS.eur(C.divBruto)+' · imposto '+NS.eur(C.divImposto))
  +stat('Mais-valias realizadas', NS.eurS(C.realAjust), classe(C.realAjust), 'XTB: '+NS.eurS(C.real)+' com ofertas')
  +stat('Mais-valias latentes', NS.eurS(C.latente), classe(C.latente), 'posições abertas · '+NS.pct(C.custoPos>0?C.latente/C.custoPos:null))
  +stat('Em caixa', NS.eur(C.caixa), '', C.total>0?NS.pctAbs(C.caixa/C.total)+' do total':'')
  +stat('Juros de caixa', NS.eur(C.jurosLiq), '', 'líquido de imposto')
  +'</div>';
 var aloc='<div class="car-card"><h3>Distribuição da carteira</h3>'
  +NS.donut(items, sel, C.total)
  +NS.listaAloc(items, sel)
  +'<p class="car-nota">Toca num segmento ou numa linha para ver o valor. A fatia «Dinheiro» é a caixa disponível.</p></div>';
 var top='<div class="car-card"><h3>Principais posições</h3><ul class="car-pos">';
 var nTop=Math.min(5, C.pos.length);
 for(i=0;i<nTop;i++){
  var q=C.pos[i];
  top+='<li><div class="car-pos-nome"><strong>'+NS.esc(q.ticker)+'</strong><small>'+NS.esc(q.nome)+'</small></div><div class="car-pos-val"><strong>'+NS.eur(q.valor)+'</strong><small>'+NS.pctAbs(q.peso)+' · <em class="'+classe(q.lucro)+'">'+NS.pct(q.ret)+'</em></small></div></li>';
 }
 top+='</ul><button type="button" class="car-btn car-btn-sec" data-car-goto="posicoes">Ver todas as posições e alocações →</button></div>';
 var atalhos='<div class="car-atalhos">'
  +'<button type="button" class="car-btn car-btn-sec" data-car-goto="rendimento">Dividendos e rendimento →</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-goto="evolucao">Evolução e risco →</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-goto="impostos">Mais-valias e impostos →</button>'
  +'</div>';
 el.innerHTML=hero+alH+stats+aloc+top+atalhos;
};

/* ---------- posições ---------- */
NS.pintaPosicoes=function(){
 var el=document.getElementById('car-pane-posicoes'); if(!el) return;
 var S=NS.S, C=NS.C; if(!S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 var i, q;
 var tab='<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Qtd.</th><th>Valor</th><th>Peso</th><th>Custo</th><th>P/L</th><th>P/L %</th><th>Rend. custo</th></tr></thead><tbody>';
 for(i=0;i<C.pos.length;i++){
  q=C.pos[i];
  tab+='<tr><td><strong>'+NS.esc(q.ticker)+'</strong><small>'+NS.esc(q.nome)+'</small></td>'
   +'<td>'+NS.numF(q.qty,4)+'</td><td>'+NS.eur(q.valor)+'</td><td>'+NS.pctAbs(q.peso)+'</td><td>'+NS.eur(q.custo)+'</td>'
   +'<td class="'+classe(q.lucro)+'">'+NS.eurS(q.lucro)+'</td><td class="'+classe(q.lucro)+'">'+NS.pct(q.ret)+'</td><td>'+NS.pctAbs(q.yoc)+'</td></tr>';
 }
 if(!C.pos.length) tab+='<tr><td colspan="8">Sem posições abertas no extrato.</td></tr>';
 tab+='</tbody></table></div>';
 var aloc='<div class="car-card"><h3>Alocação</h3><div class="car-duplo">'
  +'<div><h4>Por tipo</h4>'+NS.barrasH(C.aloc.classe)+'</div>'
  +'<div><h4>Por setor</h4>'+NS.barrasH(C.aloc.setor)+'</div>'
  +'<div><h4>Por região</h4>'+NS.barrasH(C.aloc.regiao)+'</div>'
  +'<div><h4>Por moeda</h4>'+NS.barrasH(C.aloc.moeda)+'</div>'
  +'</div></div>';
 var xray='<div class="car-card"><h3>Raio-X dos ETFs</h3>'
  +'<p class="car-nota">As posições diretas contam a 100%. Os ETFs são abertos com pesos aproximados (fixos, não são dados em tempo real).</p>'
  +'<div class="car-duplo"><div><h4>Setor (com ETFs abertos)</h4>'+NS.barrasH(C.aloc.xraySetor)+'</div>'
  +'<div><h4>Região (com ETFs abertos)</h4>'+NS.barrasH(C.aloc.xrayRegiao)+'</div></div></div>';
 var px='<div class="car-card"><h3>Detalhe por posição</h3><div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Preço</th><th>Custo médio</th><th>Valor</th><th>Rend. 12m</th><th>YoC</th></tr></thead><tbody>';
 for(i=0;i<C.pos.length;i++){
  q=C.pos[i];
  px+='<tr><td><strong>'+NS.esc(q.ticker)+'</strong><small>'+NS.esc(q.prod||'')+'</small></td><td>'+NS.eur(q.precoUnit,2)+'</td><td>'+NS.eur(q.pmUnit,2)+'</td><td>'+NS.eur(q.valor)+'</td><td>'+NS.eur(q.ttmBruto)+'</td><td>'+NS.pctAbs(q.yoc)+'</td></tr>';
 }
 px+='</tbody></table></div><p class="car-nota">Preço e custo médio por unidade, em euros (valor ÷ quantidade). Rend. 12m = dividendos brutos recebidos nos últimos 12 meses sobre esta empresa; YoC = rendimento sobre o custo.</p></div>';
 el.innerHTML='<div class="car-card"><h3>Posições abertas</h3><p class="car-sub2">'+C.pos.length+' posições · valor '+NS.eur(C.valorPos)+' · custo '+NS.eur(C.custoPos)+' · lucro <span class="'+classe(C.lucroPos)+'">'+NS.eurS(C.lucroPos)+' ('+NS.pct(C.custoPos>0?C.lucroPos/C.custoPos:null)+')</span></p>'+tab+'</div>'+aloc+xray+px;
};

/* ---------- rendimento ---------- */
function metaHtml(){
 var S=NS.S, C=NS.C, set=S.settings||{}, meta=set.metaRend||0, mes=C.ttmLiq/12;
 var pctm=meta>0?Math.min(1,mes/meta):0;
 return '<div class="car-card"><h3>Meta de rendimento passivo</h3>'
  +'<label class="car-inline"><span>Quero receber por mês (€)</span><input type="number" inputmode="decimal" min="0" step="5" data-car-meta value="'+(meta||'')+'" placeholder="100"></label>'
  +'<div id="car-meta-out">'+metaOut(meta,mes)+'</div></div>';
}
function metaOut(meta,mes){
 if(!(meta>0)) return '<p class="car-nota">Escreve um valor para veres quanto falta.</p>';
 var p=Math.min(1, mes/meta);
 return '<div class="car-prog"><span style="width:'+(p*100).toFixed(1)+'%"></span></div><p class="car-nota">Média dos últimos 12 meses: '+NS.eur(mes)+'/mês ('+NS.pctAbs(p)+' da meta). '+(mes>=meta?'Meta atingida.':'Faltam '+NS.eur(meta-mes)+'/mês.')+'</p>';
}
NS.metaOut=metaOut;
function projOut(g){
 var C=NS.C, base=C.ttmBruto, liq=C.ttmBruto>0?C.ttmLiq/C.ttmBruto:1;
 if(!(base>0)) return '<p class="car-nota">Ainda não há dividendos suficientes para projetar.</p>';
 g=isFinite(g)?g:0;
 var h='<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ano</th><th>Bruto</th><th>Líquido</th><th>Por mês</th></tr></thead><tbody>';
 [1,3,5,10].forEach(function(a){
  var v=base*Math.pow(1+g,a);
  h+='<tr><td>'+a+' ano'+(a>1?'s':'')+'</td><td>'+NS.eur(v)+'</td><td>'+NS.eur(v*liq)+'</td><td>'+NS.eur(v*liq/12)+'</td></tr>';
 });
 h+='</tbody></table></div><p class="car-nota">Projeção sem reinvestir dividendos e sem contar com compras novas: parte dos dividendos brutos recebidos nos últimos 12 meses das posições atuais, com crescimento anual de '+(g*100).toFixed(1).replace('.',',')+'%.</p>';
 return h;
}
NS.projOut=projOut;
NS.pintaRendimento=function(){
 var el=document.getElementById('car-pane-rendimento'); if(!el) return;
 var S=NS.S, C=NS.C; if(!S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 var i, set=S.settings||{}, g=(set.crescDiv===undefined?5:set.crescDiv)/100;
 var stats='<div class="car-grelha">'
  +stat('Dividendos brutos (total)', NS.eur(C.divBruto))
  +stat('Impostos retidos', NS.eur(C.divImposto), classe(C.divImposto), 'retenção na fonte')
  +stat('Dividendos líquidos', NS.eur(C.divLiq), '', 'depois de impostos')
  +stat('Últimos 12 meses (líquido)', NS.eur(C.ttmLiq), '', 'bruto '+NS.eur(C.ttmBruto))
  +stat('Média mensal (12m)', NS.eur(C.ttmLiq/12), '', 'rendimento passivo estimado')
  +stat('Rendimento sobre o custo', NS.pctAbs(C.yocTotal), '', 'YoC · yield atual '+NS.pctAbs(C.yatualTotal))
  +'</div>';
 var meta=metaHtml();
 var proj='<div class="car-card"><h3>Projeção de rendimento</h3>'
  +'<label class="car-inline"><span>Crescimento anual dos dividendos (%)</span><input type="number" inputmode="decimal" step="0.5" data-car-divgrow value="'+(g*100).toFixed(1)+'"></label>'
  +'<div id="car-proj-out">'+projOut(g)+'</div></div>';
 var cal='<div class="car-card"><h3>Próximos 12 meses (estimativa)</h3><div class="car-cal">';
 for(i=0;i<C.cal.length;i++){
  var m=C.cal[i];
  cal+='<div class="car-cal-m'+(m.valor>0?'':' vazio')+'"><span>'+MESES[m.mes]+'</span><strong>'+(m.valor>0?NS.eur(m.valor,0):'—')+'</strong>'+(m.tickers&&m.tickers.length?'<small>'+NS.esc(m.tickers.join(', '))+'</small>':'')+'</div>';
 }
 cal+='</div><p class="car-nota">Estimativa: repete os dividendos dos últimos 12 meses pelos meses em que cada empresa pagou. Não é calendário oficial.</p></div>';
 var meses=Object.keys(C.divMes).sort(), usados=meses.slice(-24), itens=[];
 for(i=0;i<usados.length;i++){
  var d=C.divMes[usados[i]];
  itens.push({label:NS.mesAnoYm(usados[i]), valor:Math.round((d.bruto+d.imposto)*100)/100, titulo:usados[i]});
 }
 var bars='<div class="car-card"><h3>Dividendos por mês (líquido)</h3>'+NS.barras(itens)+'<p class="car-nota">Últimos '+usados.length+(usados.length===1?' mês':' meses')+' com movimentos. Valores líquidos de imposto.</p></div>';
 var heat='<div class="car-card"><h3>Calendário de dividendos</h3><div class="car-heat">';
 heat+='<div class="car-heat-row car-heat-head"><span></span>'+MESES.map(function(m){ return '<span>'+m[0].toUpperCase()+'</span>'; }).join('')+'<span>Total</span></div>';
 for(i=C.anos.length-1;i>=0;i--){
  var ano=C.anos[i], arr=C.divAno[ano]||[], tot=0, maxv=0, j;
  for(j=0;j<12;j++){ var v=arr[j]||0; tot+=v; if(Math.abs(v)>maxv) maxv=Math.abs(v); }
  heat+='<div class="car-heat-row"><span class="car-heat-ano">'+NS.esc(ano)+'</span>';
  for(j=0;j<12;j++){
   var vv=arr[j]||0, op=vv&&maxv>0?Math.max(0.1,Math.min(1,Math.abs(vv)/maxv)):0;
   heat+='<span class="car-heat-c" title="'+MESES[j]+' '+ano+': '+NS.esc(NS.eur(vv))+'"><i style="opacity:'+(vv?op:0)+'"></i></span>';
  }
  heat+='<span class="car-heat-tot">'+NS.eur(tot,0)+'</span></div>';
 }
 heat+='</div><p class="car-nota">Cada quadrado é um mês; quanto mais escuro, mais dividendos líquidos nesse mês.</p></div>';
 var tks=Object.keys(C.divTk).sort(), tab='<div class="car-card"><h3>Dividendos por empresa</h3><div class="car-scroll"><table class="car-tab"><thead><tr><th>Empresa</th><th>Bruto</th><th>Imposto</th><th>Líquido</th><th>Últimos 12m</th><th>YoC</th></tr></thead><tbody>';
 for(i=0;i<tks.length;i++){
  var tk=tks[i], dv=C.divTk[tk], proxy=null;
  for(var k=0;k<C.pos.length;k++) if(C.pos[k].ticker===tk) proxy=C.pos[k];
  tab+='<tr><td><strong>'+NS.esc(tk)+'</strong></td><td>'+NS.eur(dv.bruto)+'</td><td>'+NS.eur(dv.imposto)+'</td><td>'+NS.eur(dv.bruto+dv.imposto)+'</td><td>'+NS.eur(proxy?proxy.ttmLiq:null)+'</td><td>'+(proxy?NS.pctAbs(proxy.yoc):'—')+'</td></tr>';
 }
 tab+='</tbody></table></div><p class="car-nota">Inclui dividendos de empresas que já vendeste. A coluna «Últimos 12m» e o YoC só aparecem para posições abertas.</p></div>';
 el.innerHTML=stats+meta+proj+cal+bars+heat+tab;
};

/* ---------- evolução ---------- */
NS.pintaEvolucao=function(){
 var el=document.getElementById('car-pane-evolucao'); if(!el) return;
 var S=NS.S, C=NS.C, se=C&&C.serie; if(!S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 var stats='<div class="car-grelha">'
  +stat('XIRR (anual)', NS.pct(C.xirr), classe(C.xirr), 'com o teu ritmo de depósitos')
  +stat('TWR anual', NS.pct(se.twrAnual), classe(se.twrAnual), 'retorno dos ativos')
  +stat('Volatilidade anual', NS.pctAbs(se.volAnual), '', 'desvio-padrão dos retornos mensais')
  +stat('Drawdown máximo', NS.pct(se.mdd), classe(se.mdd), 'maior queda desde um pico')
  +stat('Melhor mês', NS.pct(se.melhor), classe(se.melhor))
  +stat('Pior mês', NS.pct(se.pior), classe(se.pior))
  +stat('Sharpe', NS.numF(se.sharpe,2), '', 'retorno ajustado ao risco (taxa sem risco 2%)')
  +stat('Sortino', NS.numF(se.sortino,2), '', 'só conta a volatilidade negativa')
  +'</div>';
 var chart='<div class="car-card"><h3>Evolução da carteira</h3>'
  +NS.linha(se.pontos)
  +'<p class="car-legenda"><span><i style="background:var(--accent)"></i>Valor estimado</span><span><i class="tracejado"></i>Dinheiro investido</span></p>'
  +'<p class="car-nota">Valores mensais estimados: usam o dinheiro em caixa real, as quantidades compradas e vendidas e os preços das tuas transações, com o valor atual das posições no fim. Não é cotação diária nem inclui preços de mercado entre transações.</p></div>';
 var rets=se.retornos.slice(-12).reverse(), tab='<div class="car-card"><h3>Últimos meses</h3><div class="car-scroll"><table class="car-tab"><thead><tr><th>Mês</th><th>Valor</th><th>Investido</th><th>Fluxo</th><th>Retorno</th><th>Dividendos</th></tr></thead><tbody>';
 for(var i=0;i<rets.length;i++){
  var r=rets[i];
  tab+='<tr><td>'+NS.esc(NS.mesAno(r.t))+'</td><td>'+NS.eur(r.valor)+'</td><td>'+NS.eur(r.investido)+'</td><td>'+NS.eurS(r.fluxo)+'</td><td class="'+classe(r.r)+'">'+NS.pct(r.r)+'</td><td>'+NS.eur(r.divMes)+'</td></tr>';
 }
 if(!rets.length) tab+='<tr><td colspan="6">Ainda sem meses suficientes.</td></tr>';
 tab+='</tbody></table></div></div>';
 var snaps='<div class="car-card"><h3>Fotografias reais</h3>';
 if(S.snaps && S.snaps.length){
  snaps+='<ul class="car-snaps">';
  for(i=S.snaps.length-1;i>=0;i--){ var sn=S.snaps[i]; snaps+='<li><span>'+NS.dataPt(sn.t)+'</span><strong>'+NS.eur(sn.total)+'</strong></li>'; }
  snaps+='</ul>';
 } else snaps+='<p class="car-nota">Ainda não guardaste nenhuma fotografia. Cada importação guarda uma automaticamente; podes guardar mais em «Dados».</p>';
 snaps+='</div>';
 el.innerHTML=stats+chart+tab+snaps;
};
})(window.CAR=window.CAR||{});
'''
