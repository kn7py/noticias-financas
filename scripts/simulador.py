"""Aba Simulador de carteira: valor total para distribuir, percentagem por posição, valores em euros e gráfico circular."""
from __future__ import annotations

from dividendos import _logo_html
from portfolio import PORTFOLIO
from util import esc


def simulador_page_html(logos: dict[str, str] | None = None) -> str:
    """Vista \"Simulador\": valor total, percentagem por empresa e gráfico circular preenchido por JS."""
    logos = logos or {}
    linhas = []
    for ticker, nome, _ in PORTFOLIO:
        linhas.append(
            '<div class="sim-in">'
            f'{_logo_html(ticker, nome, logos)}'
            f'<label class="sim-in-nome" for="sim-p-{esc(ticker)}">'
            f'<strong>{esc(nome)}</strong><small>{esc(ticker)}</small></label>'
            '<div class="sim-campo">'
            f'<input id="sim-p-{esc(ticker)}" data-sim="{esc(ticker)}" data-nome="{esc(nome)}" '
            'type="text" inputmode="decimal" autocomplete="off" placeholder="0" maxlength="6" '
            f'aria-label="Percentagem que quero para {esc(nome)}"><span>%</span>'
            '</div></div>'
        )
    return (
        '<section id="vista-simulador" hidden aria-label="Simulador de carteira">'
        '<div class="sim-topo"><h2>Simulador de carteira</h2>'
        '<p class="sim-sub">Escreve o valor total que tens para distribuir e a percentagem que queres dar a cada empresa. '
        'O simulador mostra o valor em euros de cada uma.</p></div>'
        '<div class="sim-total">'
        '<label for="sim-total">Valor total que tenho para distribuir<small>O dinheiro que tens disponível para investir</small></label>'
        '<div class="sim-campo"><span>€</span>'
        '<input id="sim-total" data-sim-total type="text" inputmode="decimal" autocomplete="off" placeholder="0,00" maxlength="14" '
        'aria-label="Valor total que tenho para distribuir, em euros">'
        '</div></div>'
        '<p class="sim-soma" id="sim-soma" aria-live="polite">Soma das percentagens: 0%</p>'
        '<div class="sim-entradas" role="group" aria-label="Percentagem por empresa">' + "".join(linhas) + '</div>'
        '<div class="sim-resultado">'
        '<div class="sim-grafico-col">'
        '<div class="sim-grafico" id="sim-grafico">'
        '<svg class="sim-svg" id="sim-svg" viewBox="0 0 240 240" role="img" '
        'aria-label="Distribuição da carteira por posição">'
        '<circle class="sim-trilho" id="sim-trilho" cx="120" cy="120" r="92"></circle>'
        '<g id="sim-arcos"></g>'
        '</svg>'
        '<div class="sim-centro" id="sim-centro" aria-live="polite">'
        '<span class="sim-centro-rotulo">Total a distribuir</span>'
        '<strong class="sim-centro-valor">€ 0,00</strong>'
        '</div></div>'
        '<p class="sim-dica" id="sim-dica">Escreve o valor total e as percentagens em cima para ver a distribuição.</p>'
        '<button type="button" class="sim-voltar" id="sim-voltar" hidden>Ver total</button>'
        '</div>'
        '<div class="sim-dist">'
        '<div class="sim-dist-topo"><h3>Distribuição</h3><span>valor em euros · %</span></div>'
        '<ul class="sim-lista" id="sim-lista"></ul>'
        '</div>'
        '</div>'
        '</section>'
    )


SIM_JS = r"""
(function(){
'use strict';
var KEY='fin-simulador-v2';
var CORES=['#2c55e6','#3474f2','#3592f0','#2aaef0','#28c4de','#45d4bf','#66d99a'];
var NS='http://www.w3.org/2000/svg';
var pos=[],sel=null,total=0,soma=0;

function eur(c){
 var p=(c/100).toFixed(2).split('.');
 p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.');
 return '€ '+p.join(',');
}
function pctFmt(bps){
 if(!bps)return '0%';
 var x=bps/100;
 return x.toFixed(x%1?1:0).replace('.',',')+'%';
}
function centes(txt){
 var s=String(txt||'').replace(/\s/g,'').replace(/€/g,'');
 if(!s)return 0;
 if(s.indexOf(',')>=0){s=s.replace(/\./g,'').replace(',','.');}
 else{var p=s.split('.');if(p.length>2||(p.length===2&&p[1].length===3))s=p.join('');}
 if(!/^(\d+(\.\d*)?|\.\d+)$/.test(s))return 0;
 var n=parseFloat(s);
 return isFinite(n)&&n>0?Math.round(n*100):0;
}
function base(txt){
 var s=String(txt||'').replace(/\s/g,'').replace(/%/g,'');
 if(!s)return 0;
 if(s.indexOf(',')>=0){s=s.replace(/\./g,'').replace(',','.');}
 if(!/^(\d+(\.\d*)?|\.\d+)$/.test(s))return 0;
 var n=parseFloat(s);
 if(!isFinite(n)||n<=0)return 0;
 if(n>100)n=100;
 return Math.round(n*100);
}
function valor(q){return Math.round(total*q.bps/10000);}
function ns(tag,attrs){
 var e=document.createElementNS(NS,tag);
 for(var k in attrs)e.setAttribute(k,attrs[k]);
 return e;
}
function pt(deg){
 var a=(deg-90)*Math.PI/180;
 return [120+92*Math.cos(a),120+92*Math.sin(a)];
}
function arco(a1,a2){
 var p1=pt(a1),p2=pt(a2);
 return 'M'+p1[0].toFixed(2)+' '+p1[1].toFixed(2)+'A92 92 0 '+(a2-a1>180?1:0)+' 1 '+p2[0].toFixed(2)+' '+p2[1].toFixed(2);
}
function recolher(){
 var inpTotal=document.getElementById('sim-total');
 total=inpTotal?centes(inpTotal.value):0;
 var inputs=document.querySelectorAll('#vista-simulador input[data-sim]');
 pos=[];soma=0;
 for(var i=0;i<inputs.length;i++){
  var inp=inputs[i],b=base(inp.value);
  pos.push({ticker:inp.getAttribute('data-sim'),nome:inp.getAttribute('data-nome'),bps:b});
  soma+=b;
 }
}
function guardar(){
 var inpTotal=document.getElementById('sim-total');
 var inputs=document.querySelectorAll('#vista-simulador input[data-sim]');
 var dados={t:inpTotal?inpTotal.value.trim():'',p:{}};
 for(var i=0;i<inputs.length;i++){
  var v=inputs[i].value.trim();
  if(v)dados.p[inputs[i].getAttribute('data-sim')]=v;
 }
 try{localStorage.setItem(KEY,JSON.stringify(dados));}catch(e){}
}
function definirCentro(rot,val){
 var c=document.getElementById('sim-centro');
 if(!c)return;
 c.textContent='';
 var a=document.createElement('span');
 a.className='sim-centro-rotulo';
 a.textContent=rot;
 var b=document.createElement('strong');
 b.className='sim-centro-valor';
 b.textContent=val;
 c.appendChild(a);
 c.appendChild(b);
}
function render(){
 recolher();
 if(sel!==null&&(!pos[sel]||!pos[sel].bps))sel=null;
 var arcos=document.getElementById('sim-arcos');
 if(!arcos)return;
 arcos.textContent='';
 var ativos=[],i;
 for(i=0;i<pos.length;i++)if(pos[i].bps>0)ativos.push(i);
 var n=ativos.length,gap=3.4,disp=360-n*gap,cursor=gap/2;
 for(i=0;i<n;i++){
  var idx=ativos[i],p=pos[idx],sweep=p.bps/soma*disp,d=arco(cursor,cursor+sweep);
  var g=ns('g',{'class':'sim-seg'+(sel===idx?' sel':''),'data-i':idx,role:'button',tabindex:'0','aria-label':p.nome+' ('+p.ticker+'): '+pctFmt(p.bps)+', '+eur(valor(p))});
  g.appendChild(ns('path',{'class':'sim-arco',d:d,stroke:CORES[idx%CORES.length]}));
  g.appendChild(ns('path',{'class':'sim-hit',d:d,'pointer-events':'stroke'}));
  arcos.appendChild(g);
  cursor+=sweep+gap;
 }
 var trilho=document.getElementById('sim-trilho');
 if(trilho)trilho.style.display=n?'none':'';
 var svg=document.getElementById('sim-svg');
 if(svg)svg.classList.toggle('tem-sel',sel!==null);
 if(sel!==null){
  var sp=pos[sel];
  definirCentro(sp.nome+' ('+sp.ticker+')',eur(valor(sp)));
 }else{
  definirCentro('Total a distribuir',eur(total));
 }
 var dica=document.getElementById('sim-dica');
 if(dica)dica.textContent=sel!==null?'Toca no mesmo segmento ou em «Ver total» para voltar.':(n?'Toca num segmento para ver o nome e o valor.':'Escreve o valor total e as percentagens em cima para ver a distribuição.');
 var voltar=document.getElementById('sim-voltar');
 if(voltar)voltar.hidden=sel===null;
 var somaEl=document.getElementById('sim-soma');
 if(somaEl){
  if(soma===10000){somaEl.textContent='Soma das percentagens: 100% · tudo distribuído';somaEl.className='sim-soma';}
  else if(soma<10000){somaEl.textContent='Soma das percentagens: '+pctFmt(soma)+' · faltam '+pctFmt(10000-soma)+' por distribuir';somaEl.className='sim-soma'+(soma?' aviso':'');}
  else{somaEl.textContent='Soma das percentagens: '+pctFmt(soma)+' · excede 100% em '+pctFmt(soma-10000);somaEl.className='sim-soma aviso';}
 }
 var lista=document.getElementById('sim-lista');
 if(!lista)return;
 lista.textContent='';
 for(i=0;i<pos.length;i++){
  var q=pos[i];
  var li=document.createElement('li');
  li.className='sim-item'+(sel===i?' sel':'')+(q.bps>0?'':' zero');
  li.setAttribute('data-i',i);
  li.style.setProperty('--c',CORES[i%CORES.length]);
  var ponto=document.createElement('span');
  ponto.className='sim-ponto';
  var nome=document.createElement('span');
  nome.className='sim-nome';
  nome.textContent=q.nome;
  var small=document.createElement('small');
  small.textContent=q.ticker;
  nome.appendChild(small);
  var val=document.createElement('span');
  val.className='sim-valor';
  val.textContent=eur(valor(q));
  var pc=document.createElement('span');
  pc.className='sim-pct';
  pc.textContent=pctFmt(q.bps);
  li.appendChild(ponto);
  li.appendChild(nome);
  li.appendChild(val);
  li.appendChild(pc);
  lista.appendChild(li);
 }
}
function alternar(i){
 if(!pos[i]||!pos[i].bps)return;
 sel=sel===i?null:i;
 render();
}
function iniciarSim(){
 var box=document.getElementById('vista-simulador');
 if(!box)return;
 var inpTotal=document.getElementById('sim-total');
 var inputs=box.querySelectorAll('input[data-sim]'),guardados={};
 try{guardados=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(e){guardados={};}
 if(inpTotal&&typeof guardados.t==='string')inpTotal.value=guardados.t;
 var pcts=guardados.p||{};
 for(var i=0;i<inputs.length;i++){
  var t=inputs[i].getAttribute('data-sim');
  if(typeof pcts[t]==='string')inputs[i].value=pcts[t];
  inputs[i].addEventListener('input',function(){guardar();render();});
 }
 if(inpTotal)inpTotal.addEventListener('input',function(){guardar();render();});
 var arcos=document.getElementById('sim-arcos');
 if(arcos){
  arcos.addEventListener('click',function(e){
   var g=e.target&&e.target.closest?e.target.closest('.sim-seg'):null;
   if(g)alternar(parseInt(g.getAttribute('data-i'),10));
  });
  arcos.addEventListener('keydown',function(e){
   if(e.key!=='Enter'&&e.key!==' ')return;
   var g=e.target&&e.target.closest?e.target.closest('.sim-seg'):null;
   if(!g)return;
   e.preventDefault();
   alternar(parseInt(g.getAttribute('data-i'),10));
  });
 }
 var svg=document.getElementById('sim-svg');
 if(svg)svg.addEventListener('click',function(e){
  var g=e.target&&e.target.closest?e.target.closest('.sim-seg'):null;
  if(!g&&sel!==null){sel=null;render();}
 });
 var lista=document.getElementById('sim-lista');
 if(lista)lista.addEventListener('click',function(e){
  var li=e.target&&e.target.closest?e.target.closest('.sim-item'):null;
  if(li)alternar(parseInt(li.getAttribute('data-i'),10));
 });
 var voltar=document.getElementById('sim-voltar');
 if(voltar)voltar.addEventListener('click',function(){sel=null;render();});
 render();
}
window.addEventListener('DOMContentLoaded',iniciarSim);
})();
"""
