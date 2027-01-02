"""Carteira (parte 2): metadados dos ativos, cálculos, rendimento e risco."""
from __future__ import annotations

CAR_JS2 = r'''
(function(NS){
'use strict';

var META={
 'CSPX.UK':{n:'iShares Core S&P 500', cls:'ETF', setor:'Ações EUA', regiao:'EUA', moeda:'USD', look:true},
 'VWCE.DE':{n:'Vanguard FTSE All-World', cls:'ETF', setor:'Ações globais', regiao:'Global', moeda:'EUR', look:true},
 'XDWT.DE':{n:'Xtrackers MSCI World Info Tech', cls:'ETF', setor:'Tecnologia', regiao:'Mundo', moeda:'EUR', look:true},
 'SEC0.DE':{n:'iShares MSCI Global Semiconductors', cls:'ETF', setor:'Tecnologia', regiao:'Global', moeda:'EUR', look:true},
 'O.US':{n:'Realty Income', cls:'REIT', setor:'Imobiliário', regiao:'EUA', moeda:'USD'},
 'VICI.US':{n:'VICI Properties', cls:'REIT', setor:'Imobiliário', regiao:'EUA', moeda:'USD'},
 'MAIN.US':{n:'Main Street Capital', cls:'Ação', setor:'Financeiro', regiao:'EUA', moeda:'USD'},
 'MSFT.US':{n:'Microsoft', cls:'Ação', setor:'Tecnologia', regiao:'EUA', moeda:'USD'},
 'MSF.DE':{n:'Microsoft', cls:'Ação', setor:'Tecnologia', regiao:'EUA', moeda:'EUR'},
 'AMZN.DE':{n:'Amazon', cls:'Ação', setor:'Consumo', regiao:'EUA', moeda:'EUR'},
 'AMZN.US':{n:'Amazon', cls:'Ação', setor:'Consumo', regiao:'EUA', moeda:'USD'},
 'NVDA.US':{n:'Nvidia', cls:'Ação', setor:'Tecnologia', regiao:'EUA', moeda:'USD'},
 'PEP.US':{n:'PepsiCo', cls:'Ação', setor:'Consumo', regiao:'EUA', moeda:'USD'},
 'MCD.US':{n:"McDonald's", cls:'Ação', setor:'Consumo', regiao:'EUA', moeda:'USD'},
 'HD.US':{n:'Home Depot', cls:'Ação', setor:'Consumo', regiao:'EUA', moeda:'USD'},
 'ORCL.US':{n:'Oracle', cls:'Ação', setor:'Tecnologia', regiao:'EUA', moeda:'USD'},
 'CEG.US':{n:'Constellation Energy', cls:'Ação', setor:'Serviços públicos', regiao:'EUA', moeda:'USD'},
 'VST.US':{n:'Vistra', cls:'Ação', setor:'Serviços públicos', regiao:'EUA', moeda:'USD'},
 'GALP.PT':{n:'Galp Energia', cls:'Ação', setor:'Energia', regiao:'Portugal', moeda:'EUR'}
};
var LOOK={
 'CSPX.UK':{setor:{'Tecnologia':.33,'Financeiro':.13,'Consumo':.12,'Saúde':.09,'Comunicação':.09,'Indústria':.08,'Energia':.03,'Outros':.13}, regiao:{'EUA':1}},
 'VWCE.DE':{setor:{'Tecnologia':.26,'Financeiro':.17,'Consumo':.12,'Indústria':.11,'Saúde':.10,'Comunicação':.08,'Energia':.05,'Outros':.11}, regiao:{'EUA':.63,'Europa':.16,'Emergentes':.10,'Japão':.06,'Ásia-Pacífico':.05}},
 'XDWT.DE':{setor:{'Tecnologia':1}, regiao:{'EUA':.72,'Europa':.16,'Japão':.07,'Outros':.05}},
 'SEC0.DE':{setor:{'Tecnologia':1}, regiao:{'EUA':.60,'Europa':.20,'Ásia':.18,'Outros':.02}}
};
NS.info=function(t){
 var m=META[t];
 if(m) return m;
 var s=String(t||''), base=s.split('.')[0], suf=s.split('.')[1]||'';
 var reg=suf==='US'?'EUA':suf==='DE'?'Alemanha':suf==='PT'?'Portugal':suf==='UK'?'Reino Unido':'Outro';
 var moe=suf==='US'?'USD':suf==='DE'||suf==='PT'||suf==='FR'||suf==='NL'?'EUR':'Outro';
 return {n:base, cls:'Ação', setor:'Outro', regiao:reg, moeda:moe};
};
function r2(x){ return Math.round((x+(x>=0?1:-1)*1e-9)*100)/100; }
function soma(a){ var s=0; for(var i=0;i<a.length;i++) s+=a[i]; return s; }
function mesKey(ms){ var d=new Date(ms); return d.getUTCFullYear()+'-'+((d.getUTCMonth()+1)<10?'0':'')+(d.getUTCMonth()+1); }
function diaKey(ms){ var d=new Date(ms); return d.getUTCFullYear()+'-'+((d.getUTCMonth()+1)<10?'0':'')+(d.getUTCMonth()+1)+'-'+(d.getUTCDate()<10?'0':'')+d.getUTCDate(); }
function tkOp(op){
 if(op.ticker) return op.ticker;
 var m=String(op.com||'').match(/([A-Z0-9]{1,7}\.(?:US|DE|PT|UK))/);
 return m?m[1]:'';
}

NS.xirr=function(flows){
 if(!flows || flows.length<2) return null;
 var t0=flows[0].t;
 function npv(r){
  var s=0;
  for(var i=0;i<flows.length;i++){ var y=(flows[i].t-t0)/(365*864e5); s+=flows[i].v/Math.pow(1+r,y); }
  return s;
 }
 var lo=-0.9999, hi=10, nlo=npv(lo), nhi=npv(hi);
 if(!isFinite(nlo)||!isFinite(nhi)||nlo*nhi>0) return null;
 for(var k=0;k<100;k++){ var mid=(lo+hi)/2, nm=npv(mid); if(nlo*nm<=0){ hi=mid; nhi=nm; } else { lo=mid; nlo=nm; } }
 return (lo+hi)/2;
};

NS.serieMensal=function(S){
 var ops=S.ops||[], pos=S.abertas||[], fech=S.fechadas||[], tRef=S.dataRef||Date.now();
 var dOps={}, dCash={}, dQty={}, dPreco={}, dFlow={}, dDiv={}, fluxoMes={};
 var inicio=null, fim=Math.floor(tRef/864e5), i, j;
 function marca(d){ if(d && (inicio===null || d<inicio)) inicio=d; }
 function addPreco(d, tk, p){ if(!d || !tk || !(p>0)) return; var k=diaKey(d); if(!dPreco[k]) dPreco[k]={}; dPreco[k][tk]=p; }
 for(i=0;i<ops.length;i++){
  var op=ops[i], d=op.d; if(!d) continue;
  marca(d); var k=diaKey(d);
  dCash[k]=(dCash[k]||0)+op.amt;
  if(op.cat==='compra' || op.cat==='venda'){
   var tk=tkOp(op); if(tk){
    if(!dQty[k]) dQty[k]={};
    dQty[k][tk]=(dQty[k][tk]||0)+(op.cat==='compra'?1:-1)*(op.qty||0);
    if(op.qty>0 && op.amt) addPreco(d, tk, Math.abs(op.amt)/op.qty);
   }
  }
  if(op.cat==='deposito'){ dFlow[k]=(dFlow[k]||0)+Math.abs(op.amt); fluxoMes[mesKey(d)]=(fluxoMes[mesKey(d)]||0)+Math.abs(op.amt); }
  if(op.cat==='levantamento'){ dFlow[k]=(dFlow[k]||0)-Math.abs(op.amt); fluxoMes[mesKey(d)]=(fluxoMes[mesKey(d)]||0)-Math.abs(op.amt); }
  if(op.cat==='dividendo' || op.cat==='imposto'){
   var tk2=tkOp(op); var ym=mesKey(d);
   if(!dDiv[ym]) dDiv[ym]=0;
   dDiv[ym]+=op.amt;
  }
 }
 for(i=0;i<fech.length;i++){
  var f=fech[i];
  if(f.dtAberta){ marca(f.dtAberta); if(f.compra>0 && f.qty>0) addPreco(f.dtAberta, f.ticker, f.compra/f.qty); }
  if(f.dtFecho){
   marca(f.dtFecho);
   if(f.venda>0 && f.qty>0) addPreco(f.dtFecho, f.ticker, f.venda/f.qty);
   if(f.oferta){
    var kf=diaKey(f.dtFecho);
    dFlow[kf]=(dFlow[kf]||0)+Math.abs(f.venda);
    fluxoMes[mesKey(f.dtFecho)]=(fluxoMes[mesKey(f.dtFecho)]||0)+Math.abs(f.venda);
   }
  }
 }
 marca(tRef);
 for(i=0;i<pos.length;i++){ if(pos[i].qty>0 && pos[i].valor>0) addPreco(tRef, pos[i].ticker, pos[i].valor/pos[i].qty); }
 if(inicio===null) return {pontos:[], retornos:[], twrAnual:null, volAnual:null, mdd:null, sharpe:null, sortino:null, melhor:null, pior:null, n:0};
 var d0=Math.floor(inicio/864e5);
 if(fim-d0>4200) d0=fim-4200;
 var caixa=0, inv=0, qtd={}, precos={}, pts=[], penultimo=null;
 for(var dia=d0; dia<=fim; dia++){
  var ms=dia*86400000, k=diaKey(ms);
  if(dCash[k]) caixa+=dCash[k];
  if(dFlow[k]) inv+=dFlow[k];
  if(dQty[k]){ for(var t1 in dQty[k]){ qtd[t1]=(qtd[t1]||0)+dQty[k][t1]; if(qtd[t1]<0) qtd[t1]=0; } }
  if(dPreco[k]){ for(var t2 in dPreco[k]) precos[t2]=dPreco[k][t2]; }
  var prox=(dia+1)*86400000, fimMes=(dia===fim) || (new Date(prox).getUTCMonth()!==new Date(ms).getUTCMonth());
  if(fimMes){
   var vp=0;
   for(var t3 in qtd){ if(qtd[t3]>0){ var pr=precos[t3]; if(pr===undefined){ pr=0; } vp+=qtd[t3]*pr; } }
   var ponto={t:ms, valor:r2(caixa+vp), caixa:r2(caixa), investido:r2(inv), divMes:r2(dDiv[mesKey(ms)]||0)};
   pts.push(ponto);
  }
 }
 var rets=[];
 for(i=1;i<pts.length;i++){
  var vAnt=pts[i-1].valor, vAt=pts[i].valor;
  if(!(vAnt>0)) continue;
  var fl=fluxoMes[mesKey(pts[i].t)]||0;
  var r=(vAt-fl)/vAnt-1;
  if(!isFinite(r)) continue;
  rets.push({t:pts[i].t, r:r, fluxo:r2(fl), valor:vAt, investido:pts[i].investido, divMes:pts[i].divMes});
 }
 var idx=1, pico=1, mdd=0, n=rets.length;
 var rs=[];
 for(i=0;i<n;i++){
  idx*=(1+rets[i].r); rs.push(rets[i].r);
  if(idx>pico) pico=idx;
  var dd=idx/pico-1; if(dd<mdd) mdd=dd;
 }
 var twrAnual=null, volAnual=null, mddP=null, sharpe=null, sortino=null, melhor=null, pior=null;
 if(n>=2){
  twrAnual=Math.pow(idx,12/n)-1;
  var media=soma(rs)/n, varr=0, dside=0;
  for(i=0;i<n;i++){ var dv=rs[i]-media; varr+=dv*dv; if(rs[i]<0) dside+=rs[i]*rs[i]; }
  var volMes=Math.sqrt(varr/Math.max(1,n-1));
  volAnual=volMes*Math.sqrt(12);
  var rf=0.02, arr=twrAnual-rf;
  if(volAnual>0) sharpe=arr/volAnual;
  var down=Math.sqrt(dside/n)*Math.sqrt(12);
  if(down>0) sortino=arr/down;
  mddP=mdd;
  melhor=Math.max.apply(null,rs); pior=Math.min.apply(null,rs);
 }
 return {pontos:pts, retornos:rets, twrAnual:twrAnual, volAnual:volAnual, mdd:mddP, sharpe:sharpe, sortino:sortino, melhor:melhor, pior:pior, n:n};
};

NS.calcular=function(S){
 var ops=S.ops||[], fech=S.fechadas||[], tRef=S.dataRef||Date.now();
 var caixa=S.totais&&typeof S.totais.caixa==='number'?S.totais.caixa:0;
 var dep=0, lev=0, divBruto=0, divImposto=0, juros=0, jurosImp=0, taxas=0, i;
 var divMes={}, divAno={}, divTk={}, ttmTk={}, ttmTkLiq={};
 var corte=tRef-365.25*864e5;
 for(i=0;i<ops.length;i++){
  var op=ops[i];
  if(op.cat==='deposito') dep+=Math.abs(op.amt);
  else if(op.cat==='levantamento') lev+=Math.abs(op.amt);
  else if(op.cat==='taxa') taxas+=op.amt;
  else if(op.cat==='juro') juros+=op.amt;
  else if(op.cat==='impostoJuro') jurosImp+=op.amt;
  else if(op.cat==='dividendo' || op.cat==='imposto'){
   var isDiv=op.cat==='dividendo';
   if(isDiv) divBruto+=op.amt; else divImposto+=op.amt;
   if(op.cat==='imposto' && String(op.tipo||'').toLowerCase().indexOf('withholding')<0) continue;
   var tk=tkOp(op)||'—', d=op.d||0, ym=mesKey(d), ano=String(new Date(d).getUTCFullYear());
   if(!divMes[ym]) divMes[ym]={bruto:0, imposto:0};
   if(!divAno[ano]) divAno[ano]=new Array(12).fill(0);
   if(!divTk[tk]) divTk[tk]={bruto:0, imposto:0, nome:op.nome||tk};
   if(isDiv){ divMes[ym].bruto+=op.amt; divTk[tk].bruto+=op.amt; }
   else { divMes[ym].imposto+=op.amt; divTk[tk].imposto+=op.amt; }
   divAno[ano][new Date(d).getUTCMonth()]+=op.amt;
   if(d>=corte){
    if(!ttmTk[tk]) ttmTk[tk]={bruto:0, imposto:0};
    if(isDiv) ttmTk[tk].bruto+=op.amt; else ttmTk[tk].imposto+=op.amt;
   }
  }
 }
 var divLiq=divBruto+divImposto, jurosLiq=juros+jurosImp;
 var giftVenda=0, giftPL=0, real=0, realAjust=0;
 for(i=0;i<fech.length;i++){
  var f=fech[i]; real+=f.pl;
  if(f.oferta){ giftVenda+=Math.abs(f.venda); giftPL+=f.pl; } else realAjust+=f.pl;
 }
 var pos=[], valorPos=0, lucroPos=0, custoPos=0;
 for(i=0;i<(S.abertas||[]).length;i++){
  var p=S.abertas[i], inf=NS.info(p.ticker), custo=p.valor-p.lucro;
  valorPos+=p.valor; lucroPos+=p.lucro; custoPos+=custo;
  var dt=divTk[p.ticker]||{bruto:0, imposto:0};
  var tt=ttmTk[p.ticker]||{bruto:0, imposto:0};
  pos.push({
   ticker:p.ticker, nome:inf.n||p.nome, nomeXtb:p.nome, cls:inf.cls, setor:inf.setor, regiao:inf.regiao, moeda:inf.moeda,
   qty:p.qty, valor:p.valor, lucro:p.lucro, custo:custo, precoMedio:p.precoMedio, prod:p.prod,
   divBruto:dt.bruto, divLiq:dt.bruto+dt.imposto, ttmBruto:tt.bruto, ttmLiq:tt.bruto+tt.imposto
  });
 }
 valorPos=r2(valorPos); lucroPos=r2(lucroPos); custoPos=r2(custoPos);
 var total=r2(caixa+valorPos);
 for(i=0;i<pos.length;i++){
  var q=pos[i];
  q.peso=total>0?q.valor/total:0;
  q.pesoInv=valorPos>0?q.valor/valorPos:0;
  q.ret= q.custo>0 ? q.lucro/q.custo : null;
  q.yoc= q.custo>0 ? q.ttmBruto/q.custo : null;
  q.yatual= q.valor>0 ? q.ttmBruto/q.valor : null;
  q.precoUnit= q.qty>0 ? q.valor/q.qty : null;
  q.pmUnit= q.qty>0 ? q.custo/q.qty : null;
 }
 pos.sort(function(a,b){ return b.valor-a.valor; });
 var netExt=dep-lev+giftVenda;
 var ganho=total-netExt;
 var simples=netExt>0?ganho/netExt:null;
 var fluxos=[];
 for(i=0;i<ops.length;i++){
  var o2=ops[i];
  if(o2.cat==='deposito') fluxos.push({t:o2.d||tRef, v:-Math.abs(o2.amt)});
  else if(o2.cat==='levantamento') fluxos.push({t:o2.d||tRef, v:Math.abs(o2.amt)});
 }
 for(i=0;i<fech.length;i++){ if(fech[i].oferta && fech[i].dtFecho) fluxos.push({t:fech[i].dtFecho, v:-Math.abs(fech[i].venda)}); }
 fluxos.push({t:tRef, v:total});
 fluxos.sort(function(a,b){ return a.t-b.t; });
 var xirr=NS.xirr(fluxos);
 var serie=NS.serieMensal(S);

 // rendimento (TTM)
 var ttmBruto=0, ttmLiq=0, ttmPorTicker={};
 for(i=0;i<pos.length;i++){
  var pp=pos[i], tb=ttmTk[pp.ticker]?ttmTk[pp.ticker].bruto:0, ti=ttmTk[pp.ticker]?ttmTk[pp.ticker].imposto:0;
  ttmBruto+=tb; ttmLiq+=tb+ti; ttmPorTicker[pp.ticker]={bruto:tb, liquido:tb+ti};
 }
 var yocTotal=custoPos>0?ttmBruto/custoPos:null;
 var yatualTotal=valorPos>0?ttmBruto/valorPos:null;

 // calendário estimado: repete os dividendos dos últimos 12 meses por mês do ano
 var hoje=new Date(tRef), prox12=[];
 for(i=0;i<12;i++){
  var dd=new Date(Date.UTC(hoje.getUTCFullYear(), hoje.getUTCMonth()+1+i, 1));
  prox12.push({ym:dd.getUTCFullYear()+'-'+((dd.getUTCMonth()+1)<10?'0':'')+(dd.getUTCMonth()+1), mes:dd.getUTCMonth(), valor:0});
 }
 // aproximação do calendário: distribui o TTM líquido de cada posição pelos meses em que houve dividendos dessa empresa
 var calMes={};
 for(i=0;i<(S.abertas||[]).length;i++){
  var tkC=S.abertas[i].ticker, ttm=ttmTk[tkC]; if(!ttm || !(ttm.bruto+ttm.imposto)) continue;
  var meses=[], totBruto=ttmTk[tkC].bruto;
  var vistos={};
  for(var j=0;j<ops.length;j++){
   var o3=ops[j];
   if(o3.cat!=='dividendo' || tkOp(o3)!==tkC || (o3.d||0)<corte) continue;
   var m3=new Date(o3.d).getUTCMonth();
   if(!vistos[m3]){ vistos[m3]=0; meses.push(m3); }
   vistos[m3]+=o3.amt;
  }
  if(!meses.length) continue;
  for(i2=0;i2<12;i2++){
   var d2=prox12[i2], mm=d2.mes;
   var idxm=meses.indexOf(mm);
   if(idxm>=0){
    var quota=vistos[mm]/totBruto;
    d2.valor+=(ttm.bruto+ttm.imposto)*quota;
    if(!d2.tickers) d2.tickers=[];
    if(d2.tickers.indexOf(tkC)<0) d2.tickers.push(tkC);
   }
  }
 }
 var i2;

 // alocações
 function agrupa(chave){
  var m={};
  for(i=0;i<pos.length;i++){ var k=pos[i][chave]||'Outro'; m[k]=(m[k]||0)+pos[i].valor; }
  if(caixa>0.005){ m['Dinheiro']=(m['Dinheiro']||0)+caixa; }
  return m;
 }
 function listaDe(m, base){
  var arr=[]; for(var k in m) arr.push({label:k, valor:r2(m[k]), pct:base>0?m[k]/base:0});
  arr.sort(function(a,b){ return b.valor-a.valor; });
  return arr;
 }
 var aloc={
  posicoes: listaDe(pos.reduce(function(a,p){ a[p.ticker]=(a[p.ticker]||0)+p.valor; return a; }, caixa>0.005?{'Dinheiro':caixa}:{}), total),
  classe: listaDe(agrupa('cls'), total),
  setor: listaDe(agrupa('setor'), total),
  regiao: listaDe(agrupa('regiao'), total),
  moeda: listaDe(agrupa('moeda'), total)
 };
 function raioX(tipo){
  var m={};
  for(i=0;i<pos.length;i++){
   var p=pos[i], inf=NS.info(p.ticker), look=LOOK[p.ticker];
   if(inf.look && look && look[tipo]){
    for(var k in look[tipo]) m[k]=(m[k]||0)+p.valor*look[tipo][k];
   } else {
    var kk=p[tipo]||'Outro'; m[kk]=(m[kk]||0)+p.valor;
   }
  }
  return listaDe(m, valorPos);
 }
 aloc.xraySetor=raioX('setor');
 aloc.xrayRegiao=raioX('regiao');

 var anos=Object.keys(divAno).sort();
 var cal=prox12.map(function(x){ return {ym:x.ym, mes:x.mes, valor:r2(x.valor||0), tickers:x.tickers||[]}; });

 return {
  total:total, caixa:r2(caixa), valorPos:valorPos, lucroPos:lucroPos, custoPos:custoPos,
  dep:r2(dep), lev:r2(lev), netDep:r2(dep-lev), netExt:r2(netExt), ganho:r2(ganho), simples:simples, xirr:xirr,
  divBruto:r2(divBruto), divImposto:r2(divImposto), divLiq:r2(divLiq), juros:r2(juros), jurosImp:r2(jurosImp), jurosLiq:r2(jurosLiq), taxas:r2(taxas),
  giftVenda:r2(giftVenda), giftPL:r2(giftPL), real:r2(real), realAjust:r2(realAjust), latente:lucroPos,
  ttmBruto:r2(ttmBruto), ttmLiq:r2(ttmLiq), yocTotal:yocTotal, yatualTotal:yatualTotal,
  divTk:divTk, ttmTk:ttmTk, ttmTkLiq:ttmPorTicker, divMes:divMes, divAno:divAno, anos:anos, cal:cal,
  pos:pos, aloc:aloc, serie:serie
 };
};
})(window.CAR=window.CAR||{});
'''
