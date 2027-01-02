"""Carteira (parte 1): leitura do Excel da XTB (xlsx) e conferência dos totais."""
from __future__ import annotations

CAR_JS1 = r'''
(function(NS){
'use strict';

function txt(v){ return v===null||v===undefined?'':String(v).trim(); }
function norm(s){ return txt(s).toLowerCase().replace(/\s+/g,' '); }
function num(v){
 if(typeof v==='number') return isFinite(v)?v:0;
 var s=txt(v).replace(/[\s\u00a0\u20ac$]/g,'');
 if(!s) return 0;
 if(s.indexOf(',')>=0 && s.indexOf('.')>=0){
  if(s.lastIndexOf(',')>s.lastIndexOf('.')) s=s.replace(/\./g,'').replace(',','.');
  else s=s.replace(/,/g,'');
 } else if(s.indexOf(',')>=0){ s=s.replace(/\./g,'').replace(',','.'); }
 var x=parseFloat(s);
 return isFinite(x)?x:0;
}
function r2(x){ return Math.round((x+(x>=0?1:-1)*1e-9)*100)/100; }
function pad2(n){ return (n<10?'0':'')+n; }

/* ---------- datas ---------- */
function dataValor(v){
 var s=txt(v);
 if(!s) return null;
 if(typeof v==='number' || /^\d{5}(\.\d+)?$/.test(s)){
  var n=typeof v==='number'?v:parseFloat(s);
  if(n>20000 && n<80000) return Date.UTC(1899,11,30)+Math.round(n*86400)*1000;
 }
 var limpo=s.replace(/\s*\([^)]*\)\s*$/,'').replace(/\s+/g,' ').trim();
 var t=Date.parse(limpo);
 if(!isNaN(t)) return t;
 var m=limpo.match(/^(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?$/);
 if(m) return Date.UTC(+m[3],+m[2]-1,+m[1],+(m[4]||0),+(m[5]||0),+(m[6]||0));
 return null;
}

/* ---------- leitura de .xlsx (zip + xml), sem bibliotecas ---------- */
async function inflar(u8){
 if(typeof DecompressionStream==='undefined') throw new Error('Este navegador não consegue ler Excel. Atualiza o iOS/Safari ou usa o Chrome.');
 var ds=new DecompressionStream('deflate-raw');
 var fluxo=new Blob([u8]).stream().pipeThrough(ds);
 return new Uint8Array(await new Response(fluxo).arrayBuffer());
}
function lerZip(buf){
 var dv=new DataView(buf), u8=new Uint8Array(buf), i;
 if(u8.length<22 || dv.getUint32(0,true)!==0x04034b50) throw new Error('O ficheiro não parece um Excel (.xlsx) da XTB.');
 var eocd=-1;
 for(i=u8.length-22;i>=Math.max(0,u8.length-22-65535);i--){ if(dv.getUint32(i,true)===0x06054b50){ eocd=i; break; } }
 if(eocd<0) throw new Error('Excel inválido: não encontrei o índice do ficheiro.');
 var total=dv.getUint16(eocd+10,true), ini=dv.getUint32(eocd+16,true), ficheiros={}, p=ini;
 for(i=0;i<total;i++){
  if(p+46>u8.length || dv.getUint32(p,true)!==0x02014b50) break;
  var metodo=dv.getUint16(p+10,true), comp=dv.getUint32(p+20,true), nlen=dv.getUint16(p+28,true), elen=dv.getUint16(p+30,true), clen=dv.getUint16(p+32,true), local=dv.getUint32(p+42,true);
  var nome=new TextDecoder('utf-8').decode(u8.subarray(p+46,p+46+nlen));
  ficheiros[nome]={m:metodo, c:comp, o:local};
  p+=46+nlen+elen+clen;
 }
 return {
  ler:async function(nome){
   var f=ficheiros[nome]; if(!f) return null;
   var nl=dv.getUint16(f.o+26,true), el=dv.getUint16(f.o+28,true), inicio=f.o+30+nl+el;
   var dados=u8.subarray(inicio,inicio+f.c);
   if(f.m===0) return dados;
   if(f.m===8) return await inflar(dados);
   throw new Error('Compressão não suportada neste Excel.');
  }
 };
}
function textoNos(el){
 var ts=el.getElementsByTagName('t'), s='';
 for(var i=0;i<ts.length;i++) s+=(ts[i].textContent||'');
 return s;
}
function letraCol(ref){
 var m=String(ref||'').match(/^([A-Za-z]+)/); if(!m) return 0;
 var s=m[1].toUpperCase(), n=0;
 for(var i=0;i<s.length;i++) n=n*26+(s.charCodeAt(i)-64);
 return n-1;
}
function lerFolha(u8, ss){
 var doc=new DOMParser().parseFromString(new TextDecoder('utf-8').decode(u8),'application/xml');
 var rs=doc.getElementsByTagName('row'), rows=[];
 for(var i=0;i<rs.length;i++){
  var r=rs[i], idx=parseInt(r.getAttribute('r')||(i+1),10), linha=[];
  var cs=r.getElementsByTagName('c');
  for(var j=0;j<cs.length;j++){
   var c=cs[j], ci=c.getAttribute('r')?letraCol(c.getAttribute('r')):linha.length, t=c.getAttribute('t')||'', val='';
   if(t==='inlineStr'){ val=textoNos(c); }
   else{
    var v=c.getElementsByTagName('v')[0], bruto=v?(v.textContent||''):'';
    val=(t==='s')?(ss[parseInt(bruto,10)]||''):bruto;
   }
   linha[ci]=val;
  }
  rows[idx-1]=linha;
 }
 for(var q=0;q<rows.length;q++) if(!rows[q]) rows[q]=[];
 return rows;
}
async function lerXlsx(buf){
 var zip=lerZip(buf), ss=[], dec=new TextDecoder('utf-8');
 var ssu=await zip.ler('xl/sharedStrings.xml');
 if(ssu){
  var sd=new DOMParser().parseFromString(dec.decode(ssu),'application/xml'), sis=sd.getElementsByTagName('si');
  for(var i=0;i<sis.length;i++) ss.push(textoNos(sis[i]));
 }
 var rels={};
 var ru=await zip.ler('xl/_rels/workbook.xml.rels');
 if(ru){
  var rd=new DOMParser().parseFromString(dec.decode(ru),'application/xml'), rr=rd.getElementsByTagName('Relationship');
  for(var j=0;j<rr.length;j++) rels[rr[j].getAttribute('Id')]=rr[j].getAttribute('Target');
 }
 var wu=await zip.ler('xl/workbook.xml'); if(!wu) throw new Error('Excel sem livro (workbook).');
 var wd=new DOMParser().parseFromString(dec.decode(wu),'application/xml'), shs=wd.getElementsByTagName('sheet'), sheets={};
 for(var k=0;k<shs.length;k++){
  var sh=shs[k], nome=sh.getAttribute('name')||('Folha'+(k+1));
  var rid=sh.getAttribute('r:id')||sh.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id');
  var alvo=String(rels[rid]||('worksheets/sheet'+(k+1)+'.xml')).replace(/^\//,'');
  if(alvo.indexOf('xl/')!==0) alvo='xl/'+alvo;
  var u8=await zip.ler(alvo); if(!u8) continue;
  sheets[nome]=lerFolha(u8, ss);
 }
 return sheets;
}

/* ---------- tabelas ---------- */
function achaTab(rows, req){
 for(var i=0;i<Math.min(rows.length,25);i++){
  var linha=rows[i]||[], h=[], ok=true;
  for(var c=0;c<linha.length;c++) h.push(norm(linha[c]));
  for(var q=0;q<req.length;q++){
   var achou=false;
   for(var z=0;z<h.length;z++) if(h[z]===req[q]||h[z].indexOf(req[q])>=0){ achou=true; break; }
   if(!achou){ ok=false; break; }
  }
  if(ok) return {head:h, rows:rows.slice(i+1)};
 }
 return null;
}
function col(h, alts){
 for(var a=0;a<alts.length;a++){ for(var i=0;i<h.length;i++) if(h[i]===alts[a]) return i; }
 for(var b=0;b<alts.length;b++){ for(var j=0;j<h.length;j++) if(h[j].indexOf(alts[b])>=0) return j; }
 return -1;
}
function cel(row, idx){ return (idx>=0 && idx<row.length)?row[idx]:''; }

/* ---------- XTB ---------- */
function classCash(tipo){
 var t=norm(tipo);
 if(!t) return null;
 if(t==='total') return null;
 if(t.indexOf('subaccount transfer')>=0) return 'transferencia';
 if(t.indexOf('withholding tax')>=0 || t.indexOf('dividend tax')>=0) return 'imposto';
 if(t.indexOf('interest tax')>=0) return 'impostoJuro';
 if(t.indexOf('free funds interest')>=0 || t.indexOf('free-funds interest')>=0) return 'juro';
 if(t.indexOf('dividend')>=0) return 'dividendo';
 if(t.indexOf('deposit')>=0) return 'deposito';
 if(t.indexOf('withdraw')>=0) return 'levantamento';
 if(t.indexOf('sale')>=0 || t.indexOf('sell')>=0) return 'venda';
 if(t.indexOf('purchase')>=0 || t.indexOf('buy')>=0) return 'compra';
 if(t.indexOf('fee')>=0 || t.indexOf('commission')>=0) return 'taxa';
 if(t.indexOf('transfer')>=0) return 'transferencia';
 return 'outro';
}
function lerComentario(c){
 var s=txt(c); if(!s || s.indexOf('@')<0) return null;
 var p=s.split('@'), pre=p[0].trim(), preco=num(p[1].trim().split(/\s+/)[0]);
 var toks=pre.split(/\s+/);
 while(toks.length && /^(open|close|buy|sell)$/i.test(toks[0])) toks.shift();
 if(!toks.length) return null;
 var qf=toks.pop(), qty=num(qf.split('/')[0]);
 var tk=toks.length?toks[toks.length-1]:null;
 if(!(qty>0) || !(preco>=0)) return null;
 return {qty:qty, preco:preco, ticker:tk};
}
function tickerDe(op){
 if(op.ticker) return op.ticker;
 var m=txt(op.com).match(/([A-Z0-9]{1,7}\.(?:US|DE|PT|UK|LS|FR|NL))/);
 return m?m[1]:'';
}
function parseCash(sheet){
 var tab=achaTab(sheet, ['type','time','amount']); if(!tab) return null;
 var h=tab.head, cT=col(h,['type']), cI=col(h,['instrument']), cK=col(h,['ticker']), cTime=col(h,['time']), cAmt=col(h,['amount']), cId=col(h,['id']), cCom=col(h,['comment']), cProd=col(h,['product']), cPid=col(h,['position id']), cCat=col(h,['category']);
 var ops=[], total=null, trans=0;
 for(var r=0;r<tab.rows.length;r++){
  var row=tab.rows[r]||[], tipo=txt(cel(row,cT));
  if(!tipo) continue;
  if(norm(tipo)==='total'){ total=num(cel(row,cAmt)); continue; }
  var cat=classCash(tipo); if(!cat) continue;
  if(cat==='transferencia'){ trans++; continue; }
  var d=dataValor(cel(row,cTime)), lc=lerComentario(cel(row,cCom));
  ops.push({d:d||0, cat:cat, tipo:tipo, ticker:txt(cel(row,cK)), nome:txt(cel(row,cI)), cls:txt(cel(row,cCat)), amt:num(cel(row,cAmt)), prod:txt(cel(row,cProd)), id:txt(cel(row,cId)), pid:txt(cel(row,cPid)), qty:lc?lc.qty:0, preco:lc?lc.preco:0, com:txt(cel(row,cCom))});
 }
 ops.sort(function(a,b){ return a.d-b.d; });
 return {ops:ops, total:total, transferencias:trans};
}
function parseOpen(sheet){
 var sum={}, moeda='', asOf=null;
 for(var r0=0;r0<Math.min(sheet.length,20);r0++){
  var rr=sheet[r0]||[];
  for(var c0=0;c0<rr.length;c0++){
   if(norm(rr[c0]).indexOf('data as of')>=0 && c0+1<rr.length){ var dv=dataValor(rr[c0+1]); if(dv) asOf=dv; }
  }
 }
 var tabS=achaTab(sheet, ['product','metric','amount','currency']);
 if(tabS){
  var hs=tabS.head, cp=col(hs,['product']), cm=col(hs,['metric']), ca=col(hs,['amount']), cc=col(hs,['currency']);
  for(var i=0;i<tabS.rows.length;i++){
   var row=tabS.rows[i]||[], prod=txt(cel(row,cp)), met=norm(cel(row,cm)), cur=txt(cel(row,cc));
   if(!prod || !met) continue;
   if(met.indexOf('open position value')>=0){ if(!sum[prod]) sum[prod]={}; sum[prod].valor=num(cel(row,ca)); if(cur) sum[prod].moeda=cur; if(cur && cur.length===3) moeda=cur; }
   if(met.indexOf('open position profit')>=0){ if(!sum[prod]) sum[prod]={}; sum[prod].lucro=num(cel(row,ca)); }
  }
 }
 var tabP=achaTab(sheet, ['product','ticker','volume','value']);
 var pos=[], porLot={};
 if(tabP){
  var hp=tabP.head, p1=col(hp,['product']), p2=col(hp,['instrument/position','instrument','position']), p3=col(hp,['ticker']), p4=col(hp,['category']), p5=col(hp,['type']), p6=col(hp,['volume']), p7=col(hp,['value']), p8=col(hp,['open price']), p9=col(hp,['net profit']), p10=col(hp,['net profit %']), p11=col(hp,['open time']);
  for(var r=0;r<tabP.rows.length;r++){
   var row2=tabP.rows[r]||[], prod2=txt(cel(row2,p1)), inst=txt(cel(row2,p2)), tk=txt(cel(row2,p3)), cat=txt(cel(row2,p4)), tp=txt(cel(row2,p5));
   if(!tk || !prod2) continue;
   var vol=num(cel(row2,p6)), val=num(cel(row2,p7)), preco=num(cel(row2,p8)), lucro=num(cel(row2,p9));
   if(tp && /buy|sell/i.test(tp)){
    if(vol>0){ if(!porLot[tk]) porLot[tk]={prod:prod2, nome:inst, cls:cat, qty:0, valor:0, lucro:0}; var l=porLot[tk]; l.qty+=vol; l.valor+=val; l.lucro+=lucro; }
    continue;
   }
   if(!inst || /^\d+$/.test(inst)) continue;
   if(!(vol>0) && !(val>0)) continue;
   pos.push({prod:prod2, nome:inst, ticker:tk, cls:cat, qty:vol, valor:val, precoMedio:preco, lucro:lucro, pct:num(cel(row2,p10)), data:dataValor(cel(row2,p11))||asOf});
  }
 }
 if(!pos.length && Object.keys(porLot).length){
  Object.keys(porLot).forEach(function(k){ var x=porLot[k]; pos.push({prod:x.prod, nome:x.nome, ticker:k, cls:x.cls, qty:x.qty, valor:r2(x.valor), precoMedio:0, lucro:r2(x.lucro), pct:0, data:asOf}); });
 }
 return {pos:pos, sum:sum, asOf:asOf, moeda:moeda||'EUR'};
}
function parseClosed(sheet){
 var tab=achaTab(sheet, ['instrument','ticker','volume','close price','profit/loss']); if(!tab) return null;
 var h=tab.head, cI=col(h,['instrument']), cK=col(h,['ticker']), cCat=col(h,['category']), cTp=col(h,['type']), cV=col(h,['volume']), cOp=col(h,['open price']), cOt=col(h,['open time']), cCp=col(h,['close price']), cCt=col(h,['close time']), cProd=col(h,['product']), cPl=col(h,['profit/loss']), cPv=col(h,['purchase value']), cSv=col(h,['sale value']), cCom=col(h,['commission']), cId=col(h,['position id']), cCmt=col(h,['comment']);
 var rows=[], total=null;
 for(var r=0;r<tab.rows.length;r++){
  var row=tab.rows[r]||[], inst=txt(cel(row,cI));
  if(!inst) continue;
  if(norm(inst)==='profit/loss'){ total=num(cel(row,cPl)); continue; }
  var vol=num(cel(row,cV)); if(!(vol>0)) continue;
  var op=num(cel(row,cOp));
  rows.push({nome:inst, ticker:txt(cel(row,cK)), cls:txt(cel(row,cCat)), tipo:txt(cel(row,cTp)), qty:vol, precoAberto:op, dtAberta:dataValor(cel(row,cOt)), precoFecho:num(cel(row,cCp)), dtFecho:dataValor(cel(row,cCt)), prod:txt(cel(row,cProd)), pl:num(cel(row,cPl)), compra:num(cel(row,cPv)), venda:num(cel(row,cSv)), comissao:num(cel(row,cCom)), id:txt(cel(row,cId)), com:txt(cel(row,cCmt)), oferta:(op>0 && op<=0.01)});
 }
 rows.sort(function(a,b){ return (a.dtFecho||0)-(b.dtFecho||0); });
 return {rows:rows, total:total};
}
function acharConta(sheets){
 var nomes=Object.keys(sheets);
 for(var i=0;i<nomes.length;i++){
  var rows=sheets[nomes[i]]||[];
  for(var r=0;r<Math.min(rows.length,10);r++){
   var row=rows[r]||[];
   for(var c=0;c<row.length-1;c++) if(norm(row[c])==='account number') return txt(row[c+1]);
  }
 }
 return '';
}

NS.parseXTB=async function(buf, nomeFicheiro){
 var sheets=await lerXlsx(buf), nomes=Object.keys(sheets);
 function acha(n){ for(var i=0;i<nomes.length;i++) if(norm(nomes[i]).indexOf(n)>=0) return sheets[nomes[i]]; return null; }
 var shC=acha('cash operations'), shO=acha('open positions'), shF=acha('closed positions');
 if(!shC || !shO) throw new Error('Não encontrei as folhas "Cash Operations" e "Open Positions". Exporta o histórico da XTB em Excel (.xlsx).');
 var cash=parseCash(shC), open=parseOpen(shO), closed=shF?parseClosed(shF):{rows:[], total:null};
 if(!cash || !cash.ops.length) throw new Error('A folha Cash Operations não tem operações reconhecidas.');
 var somaOps=0, somaPos=0, somaLucro=0, somaFech=0, i;
 for(i=0;i<cash.ops.length;i++) somaOps+=cash.ops[i].amt;
 for(i=0;i<open.pos.length;i++){ somaPos+=open.pos[i].valor; somaLucro+=open.pos[i].lucro; }
 for(i=0;i<closed.rows.length;i++) somaFech+=closed.rows[i].pl;
 somaOps=r2(somaOps); somaPos=r2(somaPos); somaLucro=r2(somaLucro); somaFech=r2(somaFech);
 function chk(nome, calc, xtb){
  var ok=(xtb===null||xtb===undefined)?null:(Math.abs(calc-xtb)<=0.02);
  return {nome:nome, calc:calc, xtb:(xtb===null||xtb===undefined)?null:r2(xtb), ok:ok};
 }
 var checks=[
  chk('Dinheiro em caixa', somaOps, cash.total),
  chk('Valor das posições abertas', somaPos, open.sum?Object.keys(open.sum).reduce(function(a,k){ return a+(open.sum[k].valor||0); },0):null),
  chk('Lucro das posições abertas', somaLucro, open.sum?Object.keys(open.sum).reduce(function(a,k){ return a+(open.sum[k].lucro||0); },0):null),
  chk('Resultado de posições fechadas', somaFech, closed.total)
 ];
 var ultimaOp=cash.ops.length?cash.ops[cash.ops.length-1].d:null;
 var dataRef=open.asOf||ultimaOp||Date.now();
 return {
  v:1, ficheiro:(nomeFicheiro||'XTB.xlsx'), importado:new Date().toISOString(), conta:acharConta(sheets), moeda:open.moeda||'EUR',
  dataRef:dataRef, checks:checks, ops:cash.ops, abertas:open.pos, fechadas:closed.rows, produtos:open.sum||{},
  totais:{caixa:(cash.total===null?somaOps:cash.total), posicoes:somaPos, lucroAberto:somaLucro, fechado:(closed.total===null?somaFech:closed.total), somaFechado:somaFech, somaOps:somaOps},
  transferencias:cash.transferencias||0, settings:{}, snaps:[]
 };
};
})(window.CAR=window.CAR||{});
'''
