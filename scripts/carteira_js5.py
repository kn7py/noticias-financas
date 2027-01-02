"""Carteira (parte 5): cotações em tempo real (Worker com palavra-chave), histórico real,
dividendos de mercado, benchmark, lista de acompanhamento e alertas de preço.
Os dados ficam no telemóvel; o serviço só recebe tickers."""
from __future__ import annotations

CAR_JS5 = r'''
(function(NS){
'use strict';
var KEYM='fin-carteira-mercado-v1';
var URL_DEF='https://cotacoes-carteira-yptixw.freebuff.site';
var MESES=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
var MK={url:URL_DEF, chave:'', watch:[], alerts:[], cache:null, loading:false, msg:'', erro:false, pmt:null, ultPedido:0, timer:null};
function byId(id){ return document.getElementById(id); }
function esc(s){ return NS.esc(s); }
function agoraMs(){ return Date.now(); }
function carregarMk(){
 try{
  var o=JSON.parse(localStorage.getItem(KEYM)||'{}');
  MK.url=o.url||URL_DEF; MK.chave=o.chave||''; MK.watch=Array.isArray(o.watch)?o.watch:[];
  MK.alerts=Array.isArray(o.alerts)?o.alerts:[]; MK.cache=(o.cache&&o.cache.itens)?o.cache:null;
 }catch(e){ MK.url=URL_DEF; }
 if(!MK.url) MK.url=URL_DEF;
}
function gravarMk(){
 try{ localStorage.setItem(KEYM, JSON.stringify({url:MK.url, chave:MK.chave, watch:MK.watch, alerts:MK.alerts, cache:MK.cache})); }catch(e){}
}
function itens(){ return (MK.cache&&MK.cache.itens)||{}; }
function ymDe(ms){ var d=new Date(ms); return d.getUTCFullYear()+'-'+((d.getUTCMonth()+1)<10?'0':'')+(d.getUTCMonth()+1); }
function statM(rot, val, cls, sub){
 return '<div class="car-stat"><span class="car-rot">'+esc(rot)+'</span><strong class="'+(cls||'')+'">'+val+'</strong>'+(sub?'<small>'+sub+'</small>':'')+'</div>';
}
function classe(v){ return v>0?'sobe':(v<0?'desce':''); }

/* ---------- aplicar cotações às posições ---------- */
function aplicarLive(){
 var S=NS.S; if(!S) return;
 var c=itens(), ab=S.abertas||[], mud=0, novas=[], diaAbs=0;
 for(var i=0;i<ab.length;i++){
  var p=ab[i], it=c[p.ticker];
  if(it && it.pEur>0 && p.qty>0){
   var custo=(p.valor-p.lucro)||0;
   var val=Math.round(p.qty*it.pEur*100)/100;
   if(it.antEur>0) diaAbs+=p.qty*(it.pEur-it.antEur);
   novas.push(Object.assign({},p,{valor:val, lucro:Math.round((val-custo)*100)/100}));
   mud++;
  } else novas.push(p);
 }
 if(!mud) return;
 var C=NS.calcular(Object.assign({},S,{abertas:novas}));
 C.live=true; C.liveTs=MK.cache.ts;
 C.mkDia=null;
 if(diaAbs!==0){ C.mkDia={abs:Math.round(diaAbs*100)/100, pct:(C.total-diaAbs)!=0?diaAbs/Math.abs(C.total-diaAbs):null}; }
 for(i=0;i<C.pos.length;i++){ var q=c[C.pos[i].ticker]; if(q && q.pEur>0){ C.pos[i].pLive=q.p; C.pos[i].pEur=q.pEur; C.pos[i].varDia=q.var; C.pos[i].fonte=q.fonte; } }
 NS.C=C;
}

/* ---------- alertas ---------- */
function avaliarAlertas(){
 var c=itens(), mud=false;
 MK.alerts.forEach(function(a){
  var it=c[a.tk]; if(!it) return;
  var px=it.pEur>0?it.pEur:it.p; if(!(px>0)) return;
  if(a.disparado) return;
  var ok = a.dir==='acima' ? px>=a.alvo : px<=a.alvo;
  if(ok){ a.disparado=true; a.quando=agoraMs(); a.preco=px; mud=true; }
 });
 if(mud) gravarMk();
 return mud;
}
function bannerAlertas(){
 var dis=MK.alerts.filter(function(a){ return a.disparado; });
 if(!dis.length) return '';
 var h='<div class="car-alertas car-alert-din" style="margin-bottom:10px"><h3 style="margin:0 0 4px;font-size:.9rem">Alertas de preço</h3>';
 dis.forEach(function(a){
  h+='<p>'+esc(a.tk)+' '+(a.dir==='acima'?'subiu acima de':'desceu abaixo de')+' '+NS.eur(a.alvo)+' — agora '+NS.eur(a.preco)+' ('+NS.dataHora(a.quando)+')</p>';
 });
 h+='<p style="margin:0"><button type="button" class="car-btn car-btn-sec" data-car-goto="mercado">Ver alertas no Mercado →</button></p></div>';
 return h;
}

/* ---------- histórico real e benchmark ---------- */
function calcReal(){
 var c=itens(), S=NS.S; if(!c||!S) return null;
 var bm=c['^GSPC'], base=(bm&&bm.histEur&&bm.histEur.length>2)?bm.histEur:null;
 if(!base){ for(var k in c){ var hh=c[k]&&c[k].histEur; if(hh&&hh.length>2&&(!base||hh.length>base.length)) base=hh; } }
 if(!base) return null;
 var mapaB={}, keys=[];
 base.forEach(function(h){ var k=ymDe(h[0]); if(!(k in mapaB)) keys.push(k); mapaB[k]=h[1]; });
 keys.sort();
 var pos=[];
 (S.abertas||[]).forEach(function(p){ var it=c[p.ticker], h=it&&it.histEur; if(h&&h.length>1 && p.qty>0) pos.push({qty:p.qty, h:h}); });
 if(!pos.length) return null;
 var caixa=(NS.C&&NS.C.caixa)||0, pts=[], v0=null, b0=null;
 for(var i=0;i<keys.length;i++){
  var k=keys[i], fim=Date.parse(k+'-01T00:00:00Z')+32*864e5, tot=caixa;
  for(var j=0;j<pos.length;j++){
   var h=pos[j].h, val=null;
   for(var z=0;z<h.length;z++){ if(h[z][0]<=fim) val=h[z][1]; else break; }
   if(val===null) val=h[0][1];
   tot+=pos[j].qty*val;
  }
  var b=mapaB[k];
  if(v0===null){ v0=tot; b0=b; }
  if(v0>0 && b0>0 && b>0) pts.push({t:Date.parse(k+'-15T00:00:00Z'), v:tot/v0*100, valor:tot, b:b/b0*100, ym:k});
 }
 if(pts.length<3) return null;
 var u=pts[pts.length-1];
 return {pts:pts, ret:u.v/100-1, retBm:u.b/100-1, valor:u.valor};
}
function svgDuplo(pts){
 var W=340,H=180,L=34,R=8,T=10,B=22, i;
 var vals=[]; for(i=0;i<pts.length;i++){ vals.push(pts[i].v); vals.push(pts[i].b); }
 var hi=Math.max.apply(null,vals), lo=Math.min.apply(null,vals);
 if(hi<=lo) hi=lo+1;
 var m=(hi-lo)*0.08; hi+=m; lo-=m; if(lo>0 && lo<hi*0.5) lo=lo;
 var span=hi-lo;
 function X(i){ return L+(W-L-R)*(i/(pts.length-1)); }
 function Y(v){ return T+(H-T-B)*(1-(v-lo)/span); }
 var s='<svg class="car-svg" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Evolução real da carteira e do índice">';
 for(i=0;i<3;i++){
  var vv=lo+span*i/2, yy=Y(vv);
  s+='<line x1="'+L+'" y1="'+yy.toFixed(1)+'" x2="'+(W-R)+'" y2="'+yy.toFixed(1)+'" stroke="var(--line)" stroke-width="1"></line>';
  s+='<text x="'+(L-4)+'" y="'+(yy+3).toFixed(1)+'" text-anchor="end" font-size="8" fill="var(--muted)">'+NS.numF(vv,0)+'</text>';
 }
 function path(key){ var d=''; for(i=0;i<pts.length;i++) d+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(pts[i][key]).toFixed(1); return d; }
 s+='<path d="'+path('b')+'" fill="none" stroke="var(--muted)" stroke-width="1.4" stroke-dasharray="4 3"></path>';
 s+='<path d="'+path('v')+'" fill="none" stroke="var(--accent)" stroke-width="2.2" stroke-linejoin="round"></path>';
 var ids=[0, Math.floor((pts.length-1)/2), pts.length-1];
 for(i=0;i<ids.length;i++){
  var k=ids[i]; if(i>0 && k===ids[i-1]) continue;
  var anc=i===0?'start':(i===ids.length-1?'end':'middle');
  s+='<text x="'+X(k).toFixed(0)+'" y="'+(H-6)+'" text-anchor="'+anc+'" font-size="8" fill="var(--muted)">'+esc(NS.mesAno(pts[k].t))+'</text>';
 }
 return s+'</svg>';
}

/* ---------- dividendos com dados de mercado ---------- */
function divReal(){
 var c=itens(), S=NS.S; if(!c||!S) return null;
 if(!MK.cache) return null;
 var agora=MK.cache.ts||agoraMs(), corte=agora-365.25*864e5;
 var porTk=[], eventos=[], total=0;
 var hj=new Date(agora), cal=[];
 for(var q=0;q<12;q++){ var dd=new Date(Date.UTC(hj.getUTCFullYear(), hj.getUTCMonth()+1+q, 1)); cal.push({ym:dd.getUTCFullYear()+'-'+((dd.getUTCMonth()+1)<10?'0':'')+(dd.getUTCMonth()+1), mes:dd.getUTCMonth(), valor:0, tickers:[]}); }
 (S.abertas||[]).forEach(function(p){
  var it=c[p.ticker]; if(!it||!(it.pEur>0)||!(p.qty>0)) return;
  var fx=it.fx||1, anual=(it.divTtmEur||0)*p.qty;
  (it.divs||[]).forEach(function(d){ eventos.push({t:d[0], tk:p.ticker, eur:d[1]/fx}); });
  if(it.divTtmEur>0){
   total+=anual;
   porTk.push({tk:p.ticker, nome:it.nome||p.ticker, dps:it.divTtmEur, anual:anual, yld:it.divTtmEur/it.pEur, freq:0});
  }
  var ttm=0, porMes={};
  (it.divs||[]).forEach(function(d){
   if(d[0]>=corte && d[0]<=agora){ var e=d[1]/fx; ttm+=e; var m2=new Date(d[0]).getUTCMonth(); porMes[m2]=(porMes[m2]||0)+e; }
  });
  if(ttm>0){
   for(var i=0;i<12;i++){
    var mm=cal[i].mes;
    if(porMes[mm]){ cal[i].valor+=anual*porMes[mm]/ttm; if(cal[i].tickers.indexOf(p.ticker)<0) cal[i].tickers.push(p.ticker); }
   }
  }
 });
 if(!porTk.length && !eventos.length) return null;
 eventos.sort(function(a,b){ return b.t-a.t; });
 var mm2={};
 eventos.forEach(function(e){ if(e.t>=agora-24*30.5*864e5){ var k=ymDe(e.t); mm2[k]=(mm2[k]||0)+e.eur; } });
 var mesesPor=Object.keys(mm2).sort().slice(-24).map(function(k){ return {ym:k, valor:mm2[k]}; });
 porTk.sort(function(a,b){ return b.anual-a.anual; });
 return {total:total, porTk:porTk, eventos:eventos, mesesPor:mesesPor, cal:cal};
}

/* ---------- pedido ao Worker ---------- */
function pedirMk(forcar){
 if(!MK.chave){ MK.msg='Escreve a palavra-chave e toca em «Guardar e ligar».'; MK.erro=true; renderMercado(); return Promise.resolve(false); }
 if(MK.loading) return MK.pmt||Promise.resolve(false);
 var S=NS.S, lista=[];
 if(S && S.abertas) S.abertas.forEach(function(p){ if(p.ticker) lista.push(String(p.ticker).toUpperCase()); });
 lista.push('^GSPC');
 (MK.watch||[]).forEach(function(t){ lista.push(String(t).toUpperCase()); });
 var usados={}, fin=[];
 for(var i=0;i<lista.length && fin.length<25;i++){ var t0=lista[i]; if(!usados[t0]){ usados[t0]=1; fin.push(t0); } }
 MK.loading=true; MK.msg='A atualizar cotações…'; MK.erro=false; MK.ultPedido=agoraMs();
 renderMercado();
 var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
 var tm=setTimeout(function(){ if(ctl) ctl.abort(); }, 22000);
 var base=MK.url.replace(/\/+$/,'')+'/?r=5y&i=1mo'+(forcar?'&_='+agoraMs()+'&':'&');
 var cab={headers:{'X-Chave':MK.chave,'Accept':'application/json'},cache:'no-store',signal:ctl?ctl.signal:undefined};
 var grupos=[]; for(var g=0; g<fin.length; g+=5) grupos.push(fin.slice(g,g+5));
 MK.pmt=Promise.all(grupos.map(function(gr){
  return fetch(base+'t='+encodeURIComponent(gr.join(',')), cab).then(function(r){
   if(r.status===401) throw new Error('Palavra-chave inválida');
   if(!r.ok) throw new Error('O serviço respondeu '+r.status);
   return r.json();
  });
 }))
  .then(function(respostas){
   var recebidos={}, ts=0;
   respostas.forEach(function(j){
    if(!j||!j.ok||!j.itens) throw new Error('Resposta inválida do serviço.');
    if(j.ts>ts) ts=j.ts;
    for(var k in j.itens){ var it=j.itens[k]; if(it && it.p>0) recebidos[k]=it; }
   });
   var velho=itens(), novo={};
   fin.forEach(function(t){ if(recebidos[t]) novo[t]=recebidos[t]; else if(velho[t]) novo[t]=velho[t]; });
   MK.cache={ts:ts||agoraMs(), itens:novo};
   gravarMk();
   avaliarAlertas();
   MK.msg='Cotações atualizadas às '+NS.dataHora(MK.cache.ts)+'.';
   MK.erro=false;
   return true;
  })
  .catch(function(e){
   var motivo=((e&&e.name==='AbortError')?'tempo esgotado':(e&&e.message?e.message:String(e))).replace(/\.$/,'');
   MK.erro=true;
   MK.msg='Não consegui atualizar ('+motivo+'). '+(MK.cache?'A mostrar os últimos valores de '+NS.dataHora(MK.cache.ts)+'.':'Continuo a usar os valores do extrato XTB.');
   return false;
  })
  .then(function(ok){ clearTimeout(tm); MK.loading=false; NS.pinta(); return ok; });
 return MK.pmt;
}
function agendarSeFalta(){
 if(!MK.chave || MK.loading || !NS.S) return;
 var c=itens(), falta=false;
 for(var i=0;i<(NS.S.abertas||[]).length;i++){ if(!c[NS.S.abertas[i].ticker]){ falta=true; break; } }
 if(!falta) return;
 if(agoraMs()-MK.ultPedido<25000) return;
 if(MK.timer) clearTimeout(MK.timer);
 MK.timer=setTimeout(function(){ MK.timer=null; pedirMk(false); }, 600);
}

/* ---------- Mercado (HTML) ---------- */
function statusCard(){
 var c=MK.cache;
 var h='<div class="car-card"><h3>Mercado e cotações</h3>';
 if(MK.msg) h+='<p class="car-nota'+(MK.erro?' desce':'')+'">'+esc(MK.msg)+'</p>';
 h+='<p class="car-sub2">'+(c?('Última atualização: '+NS.dataHora(c.ts)+' · '+(MK.loading?'a atualizar…':'valores guardados neste telemóvel')):'Ainda sem cotações guardadas.')+'</p>';
 h+='<label class="car-inline"><span>Palavra-chave pessoal</span><input type="password" data-mk-f="chave" value="'+esc(MK.chave)+'" autocomplete="off" placeholder="A tua palavra-chave"></label>';
 h+='<label class="car-inline"><span>Endereço do serviço</span><input type="url" data-mk-f="url" value="'+esc(MK.url)+'" placeholder="https://..."></label>';
 h+='<p><button type="button" class="car-btn" data-mk-act="guardar">Guardar e ligar</button> <button type="button" class="car-btn car-btn-sec" data-mk-act="atualizar"'+(MK.loading?' disabled':'')+'>'+(MK.loading?'A atualizar…':'Atualizar agora')+'</button></p>';
 h+='<p class="car-nota">O serviço só recebe os tickers das posições abertas, da lista de acompanhamento e o índice de referência. Quantidades, valores e palavra-chave ficam neste telemóvel. Sem internet, uso os últimos valores guardados; se não houver, uso os valores do extrato XTB.</p></div>';
 return h;
}
function alertasCard(){
 var dis=MK.alerts.filter(function(a){ return a.disparado; });
 var h='<div class="car-card"><h3>Alertas de preço</h3>';
 if(dis.length){
  h+='<div class="car-alertas"><h4 style="margin:0 0 4px;font-size:.82rem">Atingidos</h4>';
  dis.forEach(function(a){
   h+='<p>'+esc(a.tk)+' '+(a.dir==='acima'?'acima de':'abaixo de')+' '+NS.eur(a.alvo)+' · preço '+NS.eur(a.preco)+' ('+NS.dataHora(a.quando)+') <button type="button" class="car-btn car-btn-sec" style="padding:2px 8px;min-height:0;font-size:.72rem" data-mk-rearm="'+a.id+'">Rearmar</button></p>';
  });
  h+='</div>';
 }
 var opts=[];
 (NS.S&&NS.S.abertas||[]).forEach(function(p){ if(opts.indexOf(p.ticker)<0) opts.push(p.ticker); });
 (MK.watch||[]).forEach(function(t){ if(opts.indexOf(t)<0) opts.push(t); });
 opts.push('^GSPC');
 var sel=''; opts.forEach(function(t){ sel+='<option value="'+esc(t)+'">'+esc(t)+'</option>'; });
 h+='<label class="car-inline"><span>Ativo</span><select data-mk-f="alvoTk">'+sel+'</select></label>';
 h+='<label class="car-inline"><span>Condição</span><select data-mk-f="alvoDir"><option value="acima">Preço acima de (€)</option><option value="abaixo">Preço abaixo de (€)</option></select></label>';
 h+='<label class="car-inline"><span>Valor (€)</span><input type="number" inputmode="decimal" min="0" step="0.01" data-mk-f="alvoVal" placeholder="200"></label>';
 h+='<p><button type="button" class="car-btn" data-mk-act="addalerta">Criar alerta</button></p>';
 var ativos=MK.alerts.filter(function(a){ return !a.disparado; });
 if(ativos.length){
  h+='<ul class="car-lista">';
  ativos.forEach(function(a){
   h+='<li><span class="car-lnome"><strong>'+esc(a.tk)+'</strong> · '+(a.dir==='acima'?'acima de':'abaixo de')+' '+NS.eur(a.alvo)+'</span><span class="car-lval"></span><button type="button" class="car-btn car-btn-sec" style="padding:2px 8px;min-height:0;font-size:.72rem" data-mk-rmalerta="'+a.id+'">Apagar</button></li>';
  });
  h+='</ul>';
 } else h+='<p class="car-nota">Sem alertas ativos. O aviso aparece no Resumo e aqui quando o preço em euros passar o valor que escolheres (só é verificado quando a Carteira atualiza as cotações).</p>';
 return h+'</div>';
}
function watchCard(){
 var c=itens();
 var h='<div class="car-card"><h3>Lista de acompanhamento</h3>';
 h+='<label class="car-inline"><span>Ticker (ex.: NVDA.US, VWCE.DE, IWDA.AS)</span><input type="text" data-mk-f="watch" placeholder="NVDA.US" autocapitalize="characters" autocomplete="off"></label>';
 h+='<p><button type="button" class="car-btn" data-mk-act="addwatch">Adicionar à lista</button></p>';
 if(MK.watch.length){
  h+='<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Preço</th><th>Hoje</th><th>Em €</th><th></th></tr></thead><tbody>';
  MK.watch.forEach(function(t){
   var it=c[t];
   if(it && it.p>0){
    var preco=NS.numF(it.p,2)+' '+esc(it.moeda||'');
    if(it.moeda && it.moeda!=='EUR' && it.pEur>0) preco+='<small>'+NS.eur(it.pEur)+'</small>';
    h+='<tr><td><strong>'+esc(t)+'</strong><small>'+esc((it.nome||'').slice(0,26))+'</small></td><td>'+preco+'</td><td class="'+classe(it.var)+'">'+NS.pct(it.var)+'</td><td>'+(it.pEur>0?NS.eur(it.pEur):'—')+'</td><td><button type="button" class="car-btn car-btn-sec" style="padding:2px 7px;min-height:0;font-size:.7rem" data-mk-rmwatch="'+esc(t)+'">×</button></td></tr>';
   } else {
    h+='<tr><td><strong>'+esc(t)+'</strong><small>sem cotação</small></td><td>—</td><td>—</td><td>—</td><td><button type="button" class="car-btn car-btn-sec" style="padding:2px 7px;min-height:0;font-size:.7rem" data-mk-rmwatch="'+esc(t)+'">×</button></td></tr>';
   }
  });
  h+='</tbody></table></div>';
 } else h+='<p class="car-nota">Ainda não tens ativos na lista. Podes seguir empresas ou ETFs sem os teres na carteira.</p>';
 return h+'</div>';
}
function benchCard(){
 var r=calcReal();
 var h='<div class="car-card"><h3>Evolução real e benchmark</h3>';
 if(!r){ h+='<p class="car-nota">Sem histórico de preços suficiente. Liga o serviço de cotações na secção de cima.</p></div>'; return h; }
 var dif=r.ret-r.retBm;
 h+='<div class="car-grelha">'
  +statM('Carteira (período)', NS.pct(r.ret), classe(r.ret), 'posições atuais + caixa, preços de mercado')
  +statM('S&P 500 (período)', NS.pct(r.retBm), classe(r.retBm), 'índice em euros, sem dividendos')
  +statM('Diferença', NS.pct(dif), classe(dif), r.ret>=r.retBm?'à frente do índice':'atrás do índice')
  +'</div>';
 h+=svgDuplo(r.pts);
 h+='<p class="car-legenda"><span><i style="background:var(--accent)"></i>Carteira</span><span><i class="tracejado"></i>S&P 500</span></p>';
 h+='<p class="car-nota">Valor mensal real: quantidades atuais × preço histórico de fecho (convertido para euros) mais a caixa atual. Não conta compras ou vendas antigas nem impostos; o índice é comparado em percentagem. O histórico real está na aba Evolução.</p></div>';
 return h;
}
function divCard(){
 var d=divReal();
 var h='<div class="car-card"><h3>Dividendos com dados de mercado</h3>';
 if(!d){ h+='<p class="car-nota">Ainda sem dados de dividendos. Atualiza as cotações na secção de cima.</p></div>'; return h; }
 h+='<p class="car-sub2">Rendimento anual estimado das posições atuais: <strong>'+NS.eur(d.total)+'</strong> ('+NS.eur(d.total/12)+'/mês)</p>';
 if(d.porTk.length){
  h+='<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Div./ação 12m</th><th>Rend. anual</th><th>Yield</th></tr></thead><tbody>';
  d.porTk.forEach(function(x){
   h+='<tr><td><strong>'+esc(x.tk)+'</strong><small>'+esc(x.nome.slice(0,24))+'</small></td><td>'+NS.eur(x.dps,2)+'</td><td>'+NS.eur(x.anual)+'</td><td>'+NS.pctAbs(x.yld)+'</td></tr>';
  });
  h+='</tbody></table></div>';
 }
 if(d.cal.length){
  var tem=false; d.cal.forEach(function(m){ if(m.valor>0) tem=true; });
  if(tem){
   h+='<h4>Próximos 12 meses (estimativa com pagamentos reais dos últimos 12 meses)</h4><div class="car-cal">';
   d.cal.forEach(function(m){
    h+='<div class="car-cal-m'+(m.valor>0?'':' vazio')+'"><span>'+MESES[m.mes]+'</span><strong>'+(m.valor>0?NS.eur(m.valor,m.valor<10?2:0):'—')+'</strong>'+(m.tickers.length?'<small>'+esc(m.tickers.join(', '))+'</small>':'')+'</div>';
   });
   h+='</div>';
  }
 }
 if(d.eventos.length){
  h+='<h4>Últimos dividendos pagos (por ação, em €)</h4><div class="car-scroll"><table class="car-tab"><thead><tr><th>Data</th><th>Ativo</th><th>Valor</th></tr></thead><tbody>';
  d.eventos.slice(0,12).forEach(function(e){ h+='<tr><td>'+NS.dataPt(e.t)+'</td><td><strong>'+esc(e.tk)+'</strong></td><td>'+NS.eur(e.eur,3)+'</td></tr>'; });
  h+='</tbody></table></div>';
 }
 h+='<p class="car-nota">Valores do Yahoo Finance convertidos para euros (divisão por ação). São dividendos já pagos; os próximos são uma estimativa pelos meses do último ano e as empresas podem mudar os valores. A coluna «Rendimento» da aba Rendimento continua a usar os dividendos reais recebidos na XTB.</p></div>';
 return h;
}
function renderMercado(){
 var el=byId('car-pane-mercado'); if(!el) return;
 if(!NS.S){ el.innerHTML='<p class="car-nota">Importa primeiro o extrato da XTB.</p>'; return; }
 el.innerHTML=bannerAlertas()+statusCard()+alertasCard()+benchCard()+divCard()+watchCard();
}

/* ---------- injeção nos outros separadores ---------- */
function notaResumo(){
 if(!NS.S) return '';
 var c=MK.cache;
 if(!c) return MK.chave?'Cotações ainda não atualizadas nesta sessão. Abre «Mercado».' : 'Valores do extrato XTB. Abre «Mercado» para ligar as cotações em tempo real.';
 var t='Cotações de '+NS.dataHora(c.ts)+' · posições avaliadas a preços de mercado';
 if(NS.C && NS.C.mkDia){ t+=' · hoje '+NS.eurS(NS.C.mkDia.abs)+' ('+NS.pct(NS.C.mkDia.pct)+')'; }
 return t;
}
function depoisPinta(){
 if(!NS.S) { var pm0=byId('car-pane-mercado'); if(pm0) pm0.hidden=true; return; }
 var sub=byId('car-sub'); if(sub && MK.cache) sub.textContent+=' · cotações '+NS.dataHora(MK.cache.ts);
 var res=byId('car-pane-resumo');
 if(res){
  var hero=res.querySelector('.car-hero');
  if(hero){
   var old=hero.querySelector('.car-mk-nota'); if(old) old.parentNode.removeChild(old);
   var p=document.createElement('p'); p.className='car-nota car-mk-nota'; p.textContent=notaResumo(); hero.appendChild(p);
  }
  var ab=res.querySelector('.car-alert-din'); if(ab) ab.parentNode.removeChild(ab);
  var bh=bannerAlertas(); if(bh) res.insertAdjacentHTML('afterbegin', bh);
  var cards=res.querySelectorAll('.car-card h3');
 }
 var evo=byId('car-pane-evolucao');
 if(evo){
  var oe=byId('car-mk-evo'); if(oe) oe.parentNode.removeChild(oe);
  var r=calcReal();
  var first=evo.querySelector('.car-card h3');
  if(first && first.textContent==='Evolução da carteira') first.textContent='Evolução estimada (extrato)';
  if(r){
   var h='<div class="car-card" id="car-mk-evo"><h3>Evolução real (mercado)</h3>'
    +'<div class="car-grelha">'
    +statM('Retorno real no período', NS.pct(r.ret), classe(r.ret), 'desde '+esc(NS.mesAno(r.pts[0].t)))
    +statM('S&P 500 no período', NS.pct(r.retBm), classe(r.retBm), 'índice de referência')
    +statM('Diferença', NS.pct(r.ret-r.retBm), classe(r.ret-r.retBm), r.ret>=r.retBm?'à frente':'atrás')
    +'</div>'
    +svgDuplo(r.pts)
    +'<p class="car-legenda"><span><i style="background:var(--accent)"></i>Carteira</span><span><i class="tracejado"></i>S&P 500</span></p>'
    +'<p class="car-nota">Aproximação com as quantidades atuais × preços históricos mensais de fecho (em euros) + caixa atual. Não reconstrói compras e vendas antigas. O gráfico abaixo usa o extrato da XTB.</p></div>';
   evo.insertAdjacentHTML('afterbegin', h);
  }
 }
 var ren=byId('car-pane-rendimento');
 if(ren){
  var od=byId('car-mk-div'); if(od) od.parentNode.removeChild(od);
  var d=divReal();
  if(d && d.porTk.length){
   var hd='<div class="car-card" id="car-mk-div"><h3>Dividendos com dados de mercado</h3>'
    +'<p class="car-sub2">Rendimento anual estimado das posições atuais: <strong>'+NS.eur(d.total)+'</strong> ('+NS.eur(d.total/12)+'/mês) · yield médio '+NS.pctAbs(d.total>0 && NS.C? d.total/(function(){ var s=0; NS.C.pos.forEach(function(q){ s+=q.valor; }); return s||1; })():null)+'</p>'
    +'<div class="car-scroll"><table class="car-tab"><thead><tr><th>Ativo</th><th>Div./ação 12m</th><th>Rend. anual</th><th>Yield</th></tr></thead><tbody>';
   d.porTk.forEach(function(x){ hd+='<tr><td><strong>'+esc(x.tk)+'</strong></td><td>'+NS.eur(x.dps,2)+'</td><td>'+NS.eur(x.anual)+'</td><td>'+NS.pctAbs(x.yld)+'</td></tr>'; });
   hd+='</tbody></table></div><p class="car-nota">Estimativa com dividendos por ação dos últimos 12 meses (Yahoo, em euros) × ações que tens agora. O calendário e a projeção abaixo usam os dividendos já recebidos na XTB.</p></div>';
   ren.insertAdjacentHTML('afterbegin', hd);
  }
 }
 var pm=byId('car-pane-mercado');
 if(pm) pm.hidden=!(NS.UI.tab==='mercado');
 if(pm && NS.UI.tab==='mercado') renderMercado();
 agendarSeFalta();
}
function irMercado(){
 if(!NS.S) return;
 NS.UI.tab='mercado';
 var T=['resumo','posicoes','rendimento','evolucao','planeamento','impostos','movimentos','dados'];
 T.forEach(function(t){ var p=byId('car-pane-'+t); if(p) p.hidden=true; });
 var p=byId('car-pane-mercado'); if(p){ p.hidden=false; renderMercado(); }
 var bs=document.querySelectorAll('#car-subnav button');
 for(var j=0;j<bs.length;j++) bs[j].setAttribute('aria-pressed', bs[j].getAttribute('data-car-tab')==='mercado'?'true':'false');
 var v=byId('vista-carteira'); if(v && v.scrollIntoView) try{ v.scrollIntoView({block:'start'}); }catch(e){}
}

/* ---------- ações ---------- */
function clicarMk(e){
 var t=e.target; if(!t||!t.closest) return;
 var el;
 if((el=t.closest('[data-car-goto="mercado"]'))){ irMercado(); return; }
 if((el=t.closest('[data-car-tab]'))){
  if(el.getAttribute('data-car-tab')==='mercado'){ irMercado(); }
  else { var pm=byId('car-pane-mercado'); if(pm) pm.hidden=true; }
  return;
 }
 var pane=byId('car-pane-mercado');
 if((el=t.closest('[data-mk-rearm]'))){
  var id=el.getAttribute('data-mk-rearm');
  MK.alerts.forEach(function(a){ if(String(a.id)===id){ a.disparado=false; a.quando=null; a.preco=null; } });
  gravarMk(); avaliarAlertas(); NS.pinta(); return;
 }
 if((el=t.closest('[data-mk-rmalerta]'))){
  var id2=el.getAttribute('data-mk-rmalerta');
  MK.alerts=MK.alerts.filter(function(a){ return String(a.id)!==id2; });
  gravarMk(); renderMercado(); if(NS.S) depoisPinta(); return;
 }
 if((el=t.closest('[data-mk-rmwatch]'))){
  var tk=el.getAttribute('data-mk-rmwatch');
  MK.watch=MK.watch.filter(function(x){ return x!==tk; });
  gravarMk(); renderMercado(); return;
 }
 if((el=t.closest('[data-mk-act]'))){
  var act=el.getAttribute('data-mk-act');
  if(act==='guardar'){
   var iu=pane&&pane.querySelector('[data-mk-f="url"]'), ic=pane&&pane.querySelector('[data-mk-f="chave"]');
   if(iu) MK.url=(iu.value||'').trim()||URL_DEF;
   if(ic) MK.chave=(ic.value||'').trim();
   gravarMk();
   if(MK.chave) pedirMk(true); else { MK.msg='Escreve a palavra-chave e toca em «Guardar e ligar».'; MK.erro=true; renderMercado(); }
   return;
  }
  if(act==='atualizar'){ pedirMk(true); return; }
  if(act==='addwatch'){
   var iw=pane&&pane.querySelector('[data-mk-f="watch"]');
   var w=iw?String(iw.value||'').trim().toUpperCase():'';
   if(!/^[A-Z0-9.^=\-]{1,20}$/.test(w)){ MK.msg='Ticker inválido. Usa o formato da XTB (ex.: NVDA.US) ou um símbolo Yahoo (ex.: IWDA.AS).'; MK.erro=true; renderMercado(); return; }
   if(MK.watch.indexOf(w)<0) MK.watch.push(w);
   gravarMk();
   if(MK.chave) pedirMk(true); else renderMercado();
   return;
  }
  if(act==='addalerta'){
   var st=pane&&pane.querySelector('[data-mk-f="alvoTk"]'), sd=pane&&pane.querySelector('[data-mk-f="alvoDir"]'), sv=pane&&pane.querySelector('[data-mk-f="alvoVal"]');
   var av=sv?parseFloat(String(sv.value).replace(',','.')):NaN;
   if(!(av>0) || !st){ MK.msg='Escreve um valor em euros maior que zero para o alerta.'; MK.erro=true; renderMercado(); return; }
   MK.alerts.push({id:agoraMs()+''+Math.floor(Math.random()*1000), tk:st.value, dir:sd?sd.value:'acima', alvo:av, disparado:false, quando:null, preco:null});
   gravarMk(); avaliarAlertas(); NS.pinta(); return;
  }
 }
}

/* ---------- início ---------- */
function iniciarMk(){
 var v=byId('vista-carteira'); if(!v){ return; }
 carregarMk();
 var sub=byId('car-subnav');
 if(sub && !sub.querySelector('[data-car-tab="mercado"]')){
  var b=document.createElement('button');
  b.type='button'; b.setAttribute('data-car-tab','mercado'); b.setAttribute('aria-pressed','false'); b.textContent='Mercado';
  sub.appendChild(b);
 }
 var panes=v.querySelector('.car-panes')||v;
 if(!byId('car-pane-mercado')){
  var p=document.createElement('div'); p.id='car-pane-mercado'; p.className='car-pane'; p.hidden=true;
  var last=byId('car-pane-dados');
  if(last && last.parentNode) last.parentNode.insertBefore(p, last.nextSibling); else panes.appendChild(p);
 }
 v.addEventListener('click', clicarMk);
 NS.pinta();
 if(MK.chave) setTimeout(function(){ pedirMk(false); }, 250);
 setInterval(function(){ if(MK.chave && document.visibilityState!=='hidden' && !MK.loading){ pedirMk(false); } }, 300000);
 document.addEventListener('visibilitychange', function(){
  if(document.visibilityState==='visible' && MK.chave){
   var velho=!MK.cache || (agoraMs()-MK.cache.ts>240000);
   if(velho && !MK.loading) pedirMk(false);
  }
 });
}
var pintaBase=NS.pinta;
NS.pinta=function(){
 if(MK.cache && NS.S) aplicarLive();
 pintaBase();
 depoisPinta();
};
window.addEventListener('DOMContentLoaded', iniciarMk);
})(window.CAR=window.CAR||{});
'''
