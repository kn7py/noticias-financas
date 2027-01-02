"""Carteira (parte 4): planeamento, impostos, movimentos, dados, eventos e início."""
from __future__ import annotations

CAR_JS4 = r'''
(function(NS){
'use strict';
var KEY='fin-carteira-v1';
function byId(id){ return document.getElementById(id); }
function esc(s){ return NS.esc(s); }
function eur(v,c){ return NS.eur(v,c); }
function eurS(v,c){ return NS.eurS(v,c); }
function pct(v,c){ return NS.pct(v,c); }
function pctAbs(v,c){ return NS.pctAbs(v,c); }
function classe(v){ return v>0?'sobe':(v<0?'desce':''); }
function stat(rot, val, cls, sub){ return '<div class="car-stat"><span class="car-rot">'+esc(rot)+'</span><strong class="'+(cls||'')+'">'+val+'</strong>'+(sub?'<small>'+sub+'</small>':'')+'</div>'; }
function settings(){ if(!NS.S.settings) NS.S.settings={}; return NS.S.settings; }
NS.salvar=function(){ try{ localStorage.setItem(KEY, JSON.stringify(NS.S)); }catch(e){ erro('Não consegui guardar neste navegador (armazenamento cheio ou bloqueado). Exporta um backup.', true); } };
function erro(msg, mau){ var e=byId('car-msg'); if(!e) return; if(!msg){ e.hidden=true; e.textContent=''; } else { e.hidden=false; e.textContent=msg; e.className='car-msg'+(mau?' mau':''); } }

/* ---------- planeamento ---------- */
function objetivos(){
 var C=NS.C, o=settings().objetivos||{}, tem=Object.keys(o).length>0;
 var keys=[];
 for(var i=0;i<C.pos.length;i++) keys.push({k:C.pos[i].ticker, label:C.pos[i].ticker, nome:C.pos[i].nome, atual:C.pos[i].valor});
 keys.push({k:'CAIXA', label:'Dinheiro', nome:'Caixa disponível', atual:C.caixa});
 if(!tem){
  var ig=igual(C.pos.length||1);
  for(i=0;i<C.pos.length;i++) o[C.pos[i].ticker]=ig[i];
  o['CAIXA']=0;
 }
 return {keys:keys, o:o};
}
function igual(n){
 var base=Math.floor(1000/n)/10, arr=[];
 for(var i=0;i<n;i++) arr.push(base);
 arr[n-1]=Math.round((100-base*(n-1))*10)/10;
 return arr;
}
function tabRebalance(){
 var C=NS.C, set=settings(), obj=objetivos(), extra=set.extra||0, total=C.total+extra;
 var soma=0, i;
 for(i=0;i<obj.keys.length;i++) soma+=(parseFloat(obj.o[obj.keys[i].k])||0);
 var valida=Math.abs(soma-100)<=0.5;
 var h='<div class="car-card"><h3>Objetivos e rebalanceamento</h3>'
  +'<label class="car-inline"><span>Dinheiro novo a investir (€)</span><input type="number" inputmode="decimal" min="0" step="10" data-car-extra value="'+(extra||'')+'" placeholder="0"></label>'
  +'<p class="car-sub2">Soma dos objetivos: <strong class="'+(valida?'sobe':'desce')+'">'+String(Math.round(soma*10)/10).replace('.',',')+'%</strong>'+(valida?'':' · ajusta para 100% para ver sugestões')+'</p>'
  +'<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Valor</th><th>Atual</th><th>Objetivo %</th><th>Diferença</th><th>Sugestão</th></tr></thead><tbody>';
 for(i=0;i<obj.keys.length;i++){
  var k=obj.keys[i], objv=(parseFloat(obj.o[k.k])||0), alvo=total*objv/100, delta=alvo-k.atual, atualPct=C.total>0?k.atual/C.total*100:0;
  var sug='—', scl='';
  if(valida){
   if(k.k==='CAIXA'){ if(delta<-0.5){ sug='Usar '+eur(-delta)+' na compra'; scl='sobe'; } else if(delta>0.5){ sug='Reforçar caixa '+eur(delta); scl=''; } }
   else if(delta>0.5){ sug='Comprar '+eur(delta); scl='sobe'; } else if(delta<-0.5){ sug='Vender '+eur(-delta); scl='desce'; }
  }
  h+='<tr><td><strong>'+esc(k.label)+'</strong><small>'+esc(k.nome)+'</small></td><td>'+eur(k.atual)+'</td><td>'+pctAbs(atualPct/100)+'</td>'
   +'<td><input class="car-obj" type="number" inputmode="decimal" min="0" max="100" step="0.5" data-car-obj="'+esc(k.k)+'" value="'+esc(objv)+'"></td>'
   +'<td class="'+classe(delta)+'">'+eurS(delta)+'</td><td class="'+scl+'">'+sug+'</td></tr>';
 }
 h+='</tbody></table></div>'
  +'<div class="car-acoes"><button type="button" class="car-btn car-btn-sec" data-car-obj-igual>Distribuir igual (%)</button><button type="button" class="car-btn car-btn-sec" data-car-obj-caixa>Caixa a 0</button></div>'
  +'<p class="car-nota">Compara o peso atual com o objetivo que escreveres e calcula quanto comprar ou vender para chegar lá, contando com o dinheiro novo. Não é recomendação de investimento.</p></div>';
 return h;
}
function simVals(){
 var set=settings();
 return {contrib:numInput(set.simContrib,100), retorno:numInput(set.simRetorno,7), anos:numInput(set.simAnos,10), meta:numInput(set.simMeta,0)};
}
function numInput(v,d){ var x=parseFloat(v); return isFinite(x)?x:d; }
function simCalc(v){
 var total=NS.C.total, r=v.retorno/100, anos=Math.max(0.5,v.anos), n=Math.max(1,Math.round(anos*12));
 var rm=r!==0?Math.pow(1+r,1/12)-1:0;
 var fator=Math.pow(1+rm,n);
 var fv, need=null;
 if(rm===0){ fv=total+v.contrib*n; if(v.meta>0) need=Math.max(0,(v.meta-total)/n); }
 else{
  fv=total*fator+v.contrib*(fator-1)/rm;
  if(v.meta>0){ need=total*fator>=v.meta?0:(v.meta-total*fator)*rm/(fator-1); if(!isFinite(need)||need<0) need=null; }
 }
 var inv=total+v.contrib*n;
 return {fv:fv, inv:inv, ganho:fv-inv, need:need};
}
function simOut(){
 var v=simVals(), c=simCalc(v);
 var h='<div class="car-grelha">'
  +stat('Valor dentro de '+v.anos+' anos', eur(c.fv))
  +stat('Total investido', eur(c.inv), '', 'valor atual + contribuições')
  +stat('Ganhos estimados', eurS(c.ganho), 'sobe')
  +stat('Contribuição mensal', eur(v.contrib))
  +'</div>';
 if(v.meta>0){
  h+=c.need===0?'<p class="car-ok">Com estes pressupostos, o objetivo de '+eur(v.meta)+' fica coberto.</p>':'<p class="car-nota">Para chegar a '+eur(v.meta)+' em '+v.anos+' anos precisas de investir cerca de <strong>'+eur(c.need)+' por mês</strong>.</p>';
 }
 h+='<p class="car-nota">Simulação com retorno anual fixo de '+(v.retorno).toFixed(1).replace('.',',')+'% e contribuições no fim de cada mês. Não é garantia de resultado.</p>';
 return h;
}
function tabSimulador(){
 var set=settings(), v=simVals();
 return '<div class="car-card"><h3>Simulador: e se eu continuar a investir?</h3>'
  +'<div class="car-simgrid">'
  +'<label class="car-inline"><span>Contribuição mensal (€)</span><input type="number" inputmode="decimal" min="0" step="10" data-car-sim="simContrib" value="'+esc(NS.S.settings.simContrib!==undefined?NS.S.settings.simContrib:100)+'"></label>'
  +'<label class="car-inline"><span>Retorno anual esperado (%)</span><input type="number" inputmode="decimal" step="0.5" data-car-sim="simRetorno" value="'+esc(NS.S.settings.simRetorno!==undefined?NS.S.settings.simRetorno:7)+'"></label>'
  +'<label class="car-inline"><span>Anos</span><input type="number" inputmode="numeric" min="1" max="60" step="1" data-car-sim="simAnos" value="'+esc(NS.S.settings.simAnos!==undefined?NS.S.settings.simAnos:10)+'"></label>'
  +'<label class="car-inline"><span>Objetivo (€, opcional)</span><input type="number" inputmode="decimal" min="0" step="100" data-car-sim="simMeta" value="'+esc(NS.S.settings.simMeta!==undefined?NS.S.settings.simMeta:0)+'"></label>'
  +'</div><div id="car-sim-out">'+simOut()+'</div></div>';
}
NS.pintaPlaneamento=function(){
 var el=byId('car-pane-planeamento'); if(!el) return;
 if(!NS.S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 el.innerHTML=tabRebalance()+tabSimulador()+'<div class="car-acoes"><button type="button" class="car-btn car-btn-sec" data-car-goto="dados">Dados e backup →</button></div>';
};

/* ---------- impostos ---------- */
NS.pintaImpostos=function(){
 var el=byId('car-pane-impostos'); if(!el) return;
 var S=NS.S, C=NS.C; if(!S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 var stats='<div class="car-grelha">'
  +stat('Mais-valias realizadas', eurS(C.realAjust), classe(C.realAjust), 'sem ações oferecidas')
  +stat('Ações oferecidas', eurS(C.giftPL), classe(C.giftPL), 'prémios/transferências · valor '+eur(C.giftVenda))
  +stat('Mais-valias latentes', eurS(C.latente), classe(C.latente), 'posições abertas por vender')
  +stat('Dividendos brutos', eur(C.divBruto))
  +stat('Retenção na fonte', eur(C.divImposto), classe(C.divImposto), 'imposto pago no estrangeiro')
  +stat('Dividendos líquidos', eur(C.divLiq))
  +stat('Taxas e comissões', eur(C.taxas), classe(C.taxas), 'SEC fees e outras')
  +'</div>';
 var fech=(S.fechadas||[]).slice().sort(function(a,b){ return (b.dtFecho||0)-(a.dtFecho||0); });
 var tab='<div class="car-card"><h3>Lotes fechados (mais-valias)</h3><div class="car-scroll"><table class="car-tab"><thead><tr><th>Venda</th><th>Ativo</th><th>Qtd.</th><th>Compra</th><th>Venda</th><th>Resultado</th></tr></thead><tbody>';
 var somaPl=0;
 for(var i=0;i<fech.length;i++){
  var f=fech[i]; somaPl+=f.pl;
  tab+='<tr><td>'+NS.dataPt(f.dtFecho)+'</td><td><strong>'+esc(f.ticker)+'</strong>'+(f.oferta?'<small>ação oferecida</small>':'')+'</td><td>'+NS.numF(f.qty,4)+'</td><td>'+eur(f.compra)+'</td><td>'+eur(f.venda)+'</td><td class="'+classe(f.pl)+'">'+eurS(f.pl)+'</td></tr>';
 }
 if(!fech.length) tab+='<tr><td colspan="6">Sem vendas no extrato.</td></tr>';
 tab+='</tbody><tfoot><tr><td colspan="5">Total</td><td class="'+classe(somaPl)+'">'+eurS(somaPl)+'</td></tr></tfoot></table></div>'
  +'<p class="car-nota">A XTB indica '+eur(S.totais.fechado)+' de resultado fechado; a soma dos lotes dá '+eur(somaPl)+'. Cada linha é um lote comprado e vendido, por isso as vendas parciais aparecem em várias linhas.</p></div>';
 var aviso='<div class="car-alertas"><p>Estimativa para organizares os teus apontamentos. Em Portugal, as mais-valias de ações e ETFs são tributadas em 28% (ou englobadas por opção) e os dividendos estrangeiros também têm regras próprias, com crédito pelo imposto retido no estrangeiro. As ações oferecidas têm custo de aquisição de 0,001 € na XTB; confirma o tratamento com um contabilista. Isto não é aconselhamento fiscal.</p></div>';
 var botoes='<div class="car-acoes"><button type="button" class="car-btn car-btn-sec" data-car-csv="maisvalias">Exportar mais-valias CSV</button><button type="button" class="car-btn car-btn-sec" data-car-csv="dividendos">Exportar dividendos CSV</button></div>';
 el.innerHTML=stats+aviso+tab+botoes;
};

/* ---------- movimentos ---------- */
var FILTROS=[['todos','Todos'],['compra','Compras'],['venda','Vendas'],['dividendo','Dividendos'],['imposto','Impostos'],['deposito','Depósitos'],['levantamento','Levantamentos'],['juro','Juros'],['taxa','Taxas'],['outro','Outros']];
function passaFiltro(op, f){
 if(f==='todos') return true;
 if(f==='imposto') return op.cat==='imposto' || op.cat==='impostoJuro';
 if(f==='juro') return op.cat==='juro';
 return op.cat===f;
}
NS.pintaMovimentos=function(){
 var el=byId('car-pane-movimentos'); if(!el) return;
 var S=NS.S, C=NS.C; if(!S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 var i, ops=(S.ops||[]).slice().sort(function(a,b){ return b.d-a.d; }), filt=NS.UI.txF||'todos';
 var cont={}; for(i=0;i<ops.length;i++) cont[ops[i].cat]=(cont[ops[i].cat]||0)+1;
 var chips='<div class="car-chips">';
 for(i=0;i<FILTROS.length;i++){
  var f=FILTROS[i][0], n=0;
  for(var j=0;j<ops.length;j++) if(passaFiltro(ops[j],f)) n++;
  chips+='<button type="button" data-car-txf="'+f+'" aria-pressed="'+(filt===f?'true':'false')+'">'+FILTROS[i][1]+' ('+n+')</button>';
 }
 chips+='</div>';
 var sel=[]; for(i=0;i<ops.length;i++) if(passaFiltro(ops[i],filt)) sel.push(ops[i]);
 var lim=Math.min(sel.length, NS.UI.txLim||80);
 var tab='<div class="car-card"><h3>Movimentos ('+sel.length+')</h3><div class="car-scroll"><table class="car-tab"><thead><tr><th>Data</th><th>Tipo</th><th>Ativo</th><th>Montante</th></tr></thead><tbody>';
 for(i=0;i<lim;i++){
  var op=sel[i], lab=NS.catLabel[op.cat]||op.cat;
  tab+='<tr><td>'+NS.dataPt(op.d)+'</td><td>'+esc(lab)+(op.com?'<small>'+esc(op.com)+'</small>':'')+'</td><td>'+esc(op.ticker||'—')+'</td><td class="'+classe(op.amt)+'">'+eurS(op.amt)+'</td></tr>';
 }
 if(!sel.length) tab+='<tr><td colspan="4">Sem movimentos neste filtro.</td></tr>';
 tab+='</tbody></table></div>';
 if(sel.length>lim) tab+='<button type="button" class="car-btn car-btn-sec" data-car-txmais>Mostrar mais '+Math.min(80,sel.length-lim)+'</button>';
 tab+='<p class="car-nota">Valores em euros, tal como na conta XTB. Os montantes de compras e impostos são negativos.</p></div>';
 el.innerHTML=chips+tab;
};

/* ---------- dados/backup ---------- */
function checkHtml(S){
 var h='';
 for(var i=0;i<(S.checks||[]).length;i++){
  var c=S.checks[i], est=c.ok===null?'pend':(c.ok?'ok':'mau');
  var txt=c.xtb===null?(eur(c.calc)+' (sem total na XTB)') : (c.ok? eur(c.calc) : ('calculado '+eur(c.calc)+' · XTB '+eur(c.xtb)));
  h+='<li class="car-check '+est+'"><span>'+(est==='ok'?'✓':(est==='mau'?'✗':'–'))+'</span><div><strong>'+esc(c.nome)+'</strong><small>'+esc(txt)+'</small></div></li>';
 }
 return h;
}
NS.confHtml=function(S){
 var maus=0, i;
 for(i=0;i<(S.checks||[]).length;i++) if(S.checks[i].ok===false) maus++;
 return '<div class="car-conf-in"><span class="car-conf-t'+(maus?' mau':'')+'">'+(maus?'Atenção: '+maus+' verificação(ões) não batem com a XTB':'Conferido com a XTB')+'</span><ul class="car-checks">'+checkHtml(S)+'</ul></div>';
};
NS.pintaDados=function(){
 var el=byId('car-pane-dados'); if(!el) return;
 var S=NS.S; if(!S){
  el.innerHTML='<div class="car-vazio"><h3>Sem dados</h3><p>Importa o extrato Excel da XTB (botão «Importar XTB», no topo) ou recupera um backup JSON.</p><label class="car-btn car-btn-sec">Importar backup JSON<input type="file" id="car-backup-file" accept=".json,application/json" hidden></label></div>';
  return;
 }
 var info='<div class="car-card"><h3>Ficheiro importado</h3><ul class="car-kv">'
  +'<li><span>Ficheiro</span><strong>'+esc(S.ficheiro)+'</strong></li>'
  +'<li><span>Importado em</span><strong>'+NS.dataHora(Date.parse(S.importado))+'</strong></li>'
  +'<li><span>Conta</span><strong>'+esc(S.conta||'—')+' · '+esc(S.moeda||'EUR')+'</strong></li>'
  +'<li><span>Extrato a</span><strong>'+NS.dataPt(S.dataRef)+'</strong></li>'
  +'<li><span>Operações lidas</span><strong>'+(S.ops||[]).length+'</strong></li>'
  +'<li><span>Posições abertas</span><strong>'+(S.abertas||[]).length+'</strong></li>'
  +'<li><span>Lotes fechados</span><strong>'+(S.fechadas||[]).length+'</strong></li>'
  +'<li><span>Transferências internas ignoradas</span><strong>'+(S.transferencias||0)+'</strong></li>'
  +'</ul></div>';
 var conf='<div class="car-card"><h3>Conferência com a XTB</h3><ul class="car-checks">'+checkHtml(S)+'</ul><p class="car-nota">O programa soma as linhas e compara com os totais do próprio ficheiro. Se algo não bater, aparece um aviso; os valores mostrados são sempre os calculados a partir das linhas.</p></div>';
 var backup='<div class="car-card"><h3>Backup e exportação</h3><div class="car-acoes">'
  +'<button type="button" class="car-btn" data-car-backup>Exportar backup (JSON)</button>'
  +'<label class="car-btn car-btn-sec">Importar backup JSON<input type="file" id="car-backup-file" accept=".json,application/json" hidden></label>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-csv="posicoes">Posições CSV</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-csv="transacoes">Movimentos CSV</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-csv="dividendos">Dividendos CSV</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-csv="maisvalias">Mais-valias CSV</button>'
  +'<button type="button" class="car-btn car-btn-sec" data-car-snap>Guardar fotografia de agora</button>'
  +'</div><p class="car-nota">O backup JSON guarda tudo: operações, posições, objetivos, simulações e fotografias. As CSV abrem no Excel ou Numbers.</p></div>';
 var snaps='<div class="car-card"><h3>Fotografias guardadas</h3>';
 if(S.snaps && S.snaps.length){
  snaps+='<ul class="car-snaps">';
  for(var i=S.snaps.length-1;i>=0;i--){ var sn=S.snaps[i]; snaps+='<li><span>'+NS.dataPt(sn.t)+'</span><strong>'+eur(sn.total)+'</strong></li>'; }
  snaps+='</ul>';
 } else snaps+='<p class="car-nota">Sem fotografias.</p>';
 snaps+='</div>';
 var priv='<div class="car-card"><h3>Privacidade</h3><p class="car-nota">Os teus dados ficam só neste navegador. Não há contas nem servidor. Se limpares os dados do site ou mudares de telemóvel, perdes o que não estiver num backup. A app instalada no ecrã principal pode ter um armazenamento separado do Safari. A XTB não é contatada; as cotações e dividendos vêm do teu extrato.</p></div>';
 var perigo='<div class="car-acoes"><button type="button" class="car-btn car-btn-perigo" data-car-apagar>Apagar todos os dados da carteira</button><button type="button" class="car-btn car-btn-sec" data-car-reset>Repor definições</button></div>';
 el.innerHTML=info+conf+backup+snaps+priv+perigo;
};

/* ---------- ficheiros ---------- */
function descarregar(nome, mime, conteudo){
 var blob=new Blob([conteudo], {type:mime});
 var url=URL.createObjectURL(blob), a=document.createElement('a');
 a.href=url; a.download=nome; document.body.appendChild(a); a.click(); document.body.removeChild(a);
 setTimeout(function(){ URL.revokeObjectURL(url); }, 1500);
}
function csvCampo(v){ var s=String(v===null||v===undefined?'':v); if(/[";\n\r]/.test(s)) s='"'+s.replace(/"/g,'""')+'"'; return s; }
function csvNum(v,c){ if(v===null||v===undefined||!isFinite(v)) return ''; return Number(v).toFixed(c===undefined?2:c).replace('.',','); }
function csv(linhas){ return '\uFEFF'+linhas.map(function(l){ return l.map(csvCampo).join(';'); }).join('\r\n')+'\r\n'; }
function hojeNome(){ var d=new Date(); return d.getUTCFullYear()+('0'+(d.getUTCMonth()+1)).slice(-2)+('0'+d.getUTCDate()).slice(-2); }
function exportar(tipo){
 var S=NS.S, C=NS.C; if(!S) return;
 var linhas=[], i;
 if(tipo==='posicoes'){
  linhas.push(['Ativo','Empresa','Quantidade','Valor_EUR','Peso_%','Custo_EUR','Lucro_EUR','Lucro_%','Dividendos_12m_EUR','YoC_%']);
  for(i=0;i<C.pos.length;i++){ var p=C.pos[i]; linhas.push([p.ticker,p.nome,csvNum(p.qty,4),csvNum(p.valor),csvNum(p.peso*100,1),csvNum(p.custo),csvNum(p.lucro),csvNum(p.ret===null?null:p.ret*100,1),csvNum(p.ttmBruto),csvNum(p.yoc===null?null:p.yoc*100,1)]); }
  descarregar('carteira-posicoes-'+hojeNome()+'.csv','text/csv;charset=utf-8',csv(linhas)); return;
 }
 if(tipo==='transacoes'){
  linhas.push(['Data','Tipo','Ativo','Quantidade','Preco','Montante_EUR','Descricao']);
  var ops=(S.ops||[]).slice().sort(function(a,b){ return a.d-b.d; });
  for(i=0;i<ops.length;i++){ var o=ops[i]; linhas.push([NS.dataPt(o.d),NS.catLabel[o.cat]||o.cat,o.ticker||'',csvNum(o.qty,6),csvNum(o.preco,4),csvNum(o.amt),o.com||'']); }
  descarregar('carteira-movimentos-'+hojeNome()+'.csv','text/csv;charset=utf-8',csv(linhas)); return;
 }
 if(tipo==='dividendos'){
  linhas.push(['Data','Empresa','Tipo','Valor_EUR']);
  var ds=(S.ops||[]).filter(function(x){ return x.cat==='dividendo' || (x.cat==='imposto' && String(x.tipo||'').toLowerCase().indexOf('withholding')>=0); }).sort(function(a,b){ return a.d-b.d; });
  for(i=0;i<ds.length;i++){ var dd=ds[i]; linhas.push([NS.dataPt(dd.d),dd.ticker||'',NS.catLabel[dd.cat]||dd.cat,csvNum(dd.amt)]); }
  descarregar('carteira-dividendos-'+hojeNome()+'.csv','text/csv;charset=utf-8',csv(linhas)); return;
 }
 if(tipo==='maisvalias'){
  linhas.push(['Data_compra','Data_venda','Ativo','Quantidade','Compra_EUR','Venda_EUR','Resultado_EUR','Oferta']);
  var fs=(S.fechadas||[]).slice().sort(function(a,b){ return (a.dtFecho||0)-(b.dtFecho||0); });
  for(i=0;i<fs.length;i++){ var f=fs[i]; linhas.push([NS.dataPt(f.dtAberta),NS.dataPt(f.dtFecho),f.ticker,csvNum(f.qty,4),csvNum(f.compra),csvNum(f.venda),csvNum(f.pl),f.oferta?'sim':'nao']); }
  descarregar('carteira-maisvalias-'+hojeNome()+'.csv','text/csv;charset=utf-8',csv(linhas)); return;
 }
}
function guardarSnap(){
 var C=NS.C, S=NS.S, d={t:S.dataRef, total:C.total, caixa:C.caixa, posicoes:C.valorPos, investido:C.netExt};
 var arr=S.snaps||[], dia=Math.floor(d.t/864e5);
 for(var i=0;i<arr.length;i++) if(Math.floor(arr[i].t/864e5)===dia){ arr[i]=d; S.snaps=arr; NS.salvar(); return; }
 arr.push(d); S.snaps=arr; NS.salvar();
}

/* ---------- importar ---------- */
async function importarFicheiro(file){
 if(!file) return;
 erro('A ler o ficheiro…', false);
 try{
  var buf=await file.arrayBuffer();
  var novo=await NS.parseXTB(buf, file.name);
  var antigo=NS.S;
  if(antigo){ novo.settings=antigo.settings||{}; novo.snaps=antigo.snaps||[]; }
  NS.S=novo; NS.C=NS.calcular(novo);
  guardarSnap();
  NS.UI.tab='resumo'; NS.UI.sel=null;
  NS.salvar();
  NS.pinta();
  erro('', false);
 }catch(err){
  erro('Não consegui ler o ficheiro: '+(err&&err.message?err.message:String(err)), true);
 }
 var inp=byId('car-file'); if(inp) inp.value='';
}
function importarBackup(file){
 if(!file) return;
 var leitor=new FileReader();
 leitor.onload=function(){
  try{
   var S=JSON.parse(String(leitor.result||''));
   if(!S || S.v!==1 || !Array.isArray(S.ops) || !Array.isArray(S.abertas)) throw new Error('Backup inválido.');
   NS.S=S; if(!S.settings) S.settings={}; if(!S.snaps) S.snaps=[];
   NS.C=NS.calcular(S); NS.salvar(); NS.UI.tab='resumo'; NS.UI.sel=null; NS.pinta(); erro('', false);
  }catch(e){ erro('Backup inválido: '+e.message, true); }
  var b=byId('car-backup-file'); if(b) b.value='';
 };
 leitor.readAsText(file);
}

/* ---------- vistas ---------- */
var TABS=['resumo','posicoes','rendimento','evolucao','planeamento','impostos','movimentos','dados'];
NS.irPara=function(tab){
 if(TABS.indexOf(tab)<0) tab='resumo';
 NS.UI.tab=tab;
 for(var i=0;i<TABS.length;i++){ var p=byId('car-pane-'+TABS[i]); if(p) p.hidden=(TABS[i]!==tab); }
 var bs=document.querySelectorAll('#car-subnav button');
 for(var j=0;j<bs.length;j++) bs[j].setAttribute('aria-pressed', bs[j].getAttribute('data-car-tab')===tab?'true':'false');
 var v=byId('vista-carteira'); if(v && v.scrollIntoView) try{ v.scrollIntoView({block:'start'}); }catch(e){}
};
NS.pinta=function(){
 var S=NS.S, sub=byId('car-sub'), nav=byId('car-subnav'), conf=byId('car-conf');
 if(sub) sub.textContent=S?('Extrato a '+NS.dataPt(S.dataRef)+(S.ficheiro?' · '+S.ficheiro:'')):'Ainda sem dados. Importa o relatório Excel da XTB.';
 if(nav) nav.hidden=!S;
 if(conf){ if(S && S.checks){ conf.innerHTML=NS.confHtml(S); conf.hidden=false; } else { conf.innerHTML=''; conf.hidden=true; } }
 NS.pintaResumo(); NS.pintaPosicoes(); NS.pintaRendimento(); NS.pintaEvolucao();
 NS.pintaPlaneamento(); NS.pintaImpostos(); NS.pintaMovimentos(); NS.pintaDados();
 var tab=S?(NS.UI.tab||'resumo'):'resumo';
 if(!S){ NS.UI.tab='resumo'; tab='resumo'; }
 for(var i=0;i<TABS.length;i++){ var p=byId('car-pane-'+TABS[i]); if(p) p.hidden=(TABS[i]!==tab); }
 var bs=document.querySelectorAll('#car-subnav button');
 for(var j=0;j<bs.length;j++) bs[j].setAttribute('aria-pressed', bs[j].getAttribute('data-car-tab')===tab?'true':'false');
};

/* ---------- eventos ---------- */
function clicar(e){
 var t=e.target; if(!t||!t.closest) return;
 var el;
 if((el=t.closest('[data-car-tab]'))){ NS.irPara(el.getAttribute('data-car-tab')); return; }
 if((el=t.closest('[data-car-goto]'))){ NS.irPara(el.getAttribute('data-car-goto')); return; }
 if((el=t.closest('[data-car-slice]'))){ var ix=parseInt(el.getAttribute('data-car-slice'),10); NS.UI.sel=(NS.UI.sel===ix?null:ix); NS.pintaResumo(); return; }
 if(t.closest('[data-car-backup]')){ descarregar('carteira-backup-'+hojeNome()+'.json','application/json',JSON.stringify(NS.S)); return; }
 if((el=t.closest('[data-car-csv]'))){ exportar(el.getAttribute('data-car-csv')); return; }
 if((el=t.closest('[data-car-snap]'))){ guardarSnap(); NS.pintaDados(); NS.pintaEvolucao(); return; }
 if((el=t.closest('[data-car-txf]'))){ NS.UI.txF=el.getAttribute('data-car-txf'); NS.UI.txLim=80; NS.pintaMovimentos(); return; }
 if(t.closest('[data-car-txmais]')){ NS.UI.txLim=(NS.UI.txLim||80)+80; NS.pintaMovimentos(); return; }
 if(t.closest('[data-car-obj-igual]')){
  var ob={}, C=NS.C, ig=igual(C.pos.length||1);
  for(var i=0;i<C.pos.length;i++) ob[C.pos[i].ticker]=ig[i]; ob['CAIXA']=0;
  settings().objetivos=ob; NS.salvar(); NS.pintaPlaneamento(); return;
 }
 if(t.closest('[data-car-obj-caixa]')){ var o2=objetivos().o; o2['CAIXA']=0; settings().objetivos=o2; NS.salvar(); NS.pintaPlaneamento(); return; }
 if(t.closest('[data-car-reset]')){ if(!window.confirm('Repor as definições (objetivos, simulador, metas)? Os dados importados ficam.')) return; NS.S.settings={}; NS.salvar(); NS.pinta(); return; }
 if(t.closest('[data-car-apagar]')){
  if(!window.confirm('Apagar todos os dados da carteira neste navegador? Esta ação não pode ser anulada.')) return;
  NS.S=null; NS.C=null; try{ localStorage.removeItem(KEY); }catch(err){}
  NS.UI.sel=null; NS.UI.tab='resumo'; NS.pinta(); erro('', false); return;
 }
}
function mudar(e){
 var t=e.target; if(!t) return;
 if(t.id==='car-file'){ importarFicheiro(t.files&&t.files[0]); return; }
 if(t.id==='car-backup-file'){ importarBackup(t.files&&t.files[0]); return; }
 if(t.hasAttribute && t.hasAttribute('data-car-obj')){
  var k=t.getAttribute('data-car-obj'), o=objetivos().o; o[k]=parseFloat(t.value); if(!isFinite(o[k])) o[k]=0;
  settings().objetivos=o; NS.salvar(); NS.pintaPlaneamento(); return;
 }
 if(t.hasAttribute && t.hasAttribute('data-car-extra')){ settings().extra=Math.max(0,parseFloat(t.value)||0); NS.salvar(); NS.pintaPlaneamento(); return; }
 if(t.hasAttribute && t.hasAttribute('data-car-meta')){ settings().metaRend=Math.max(0,parseFloat(t.value)||0); NS.salvar(); var mo=byId('car-meta-out'); if(mo) mo.innerHTML=NS.metaOut(settings().metaRend, NS.C.ttmLiq/12); return; }
 if(t.hasAttribute && t.hasAttribute('data-car-divgrow')){ var g=parseFloat(t.value); settings().crescDiv=isFinite(g)?g:5; NS.salvar(); var po=byId('car-proj-out'); if(po) po.innerHTML=NS.projOut((settings().crescDiv||0)/100); return; }
 if(t.hasAttribute && t.hasAttribute('data-car-sim')){ var at=t.getAttribute('data-car-sim'), v=parseFloat(t.value); settings()[at]=isFinite(v)?v:0; NS.salvar(); var so=byId('car-sim-out'); if(so) so.innerHTML=simOut(); return; }
}
function escrever(e){
 var t=e.target; if(!t||!t.hasAttribute) return;
 if(t.hasAttribute('data-car-meta')){ var mo=byId('car-meta-out'); if(mo){ settings().metaRend=Math.max(0,parseFloat(t.value)||0); mo.innerHTML=NS.metaOut(settings().metaRend, NS.C.ttmLiq/12); } return; }
 if(t.hasAttribute('data-car-divgrow')){ var g=parseFloat(t.value); var po=byId('car-proj-out'); if(po) po.innerHTML=NS.projOut((isFinite(g)?g:0)/100); return; }
 if(t.hasAttribute('data-car-sim')){ var at=t.getAttribute('data-car-sim'), v=parseFloat(t.value); settings()[at]=isFinite(v)?v:0; var so=byId('car-sim-out'); if(so) so.innerHTML=simOut(); return; }
}
function iniciarCar(){
 var el=byId('vista-carteira'); if(!el) return;
 try{
  var raw=localStorage.getItem(KEY);
  if(raw){ var S=JSON.parse(raw); if(S && S.v===1 && Array.isArray(S.ops) && Array.isArray(S.abertas)){ NS.S=S; if(!S.settings) S.settings={}; if(!S.snaps) S.snaps=[]; NS.C=NS.calcular(S); } }
 }catch(e){ NS.S=null; NS.C=null; }
 el.addEventListener('click', clicar);
 el.addEventListener('change', mudar);
 el.addEventListener('input', escrever);
 NS.pinta();
}
window.addEventListener('DOMContentLoaded', iniciarCar);
})(window.CAR=window.CAR||{});
'''
