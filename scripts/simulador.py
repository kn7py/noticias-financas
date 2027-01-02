"""Aba Simulador de carteira: valores por posição, gráfico circular e percentagens."""
from __future__ import annotations

from dividendos import _logo_html
from portfolio import PORTFOLIO
from util import esc


def simulador_page_html(logos: dict[str, str] | None = None) -> str:
    """Vista \"Simulador\": campos de valor por empresa e gráfico circular preenchido por JS."""
    logos = logos or {}
    linhas = []
    for ticker, nome, _ in PORTFOLIO:
        linhas.append(
            '<div class="sim-in">'
            f'{_logo_html(ticker, nome, logos)}'
            f'<label class="sim-in-nome" for="sim-v-{esc(ticker)}">'
            f'<strong>{esc(nome)}</strong><small>{esc(ticker)}</small></label>'
            '<div class="sim-campo"><span>€</span>'
            f'<input id="sim-v-{esc(ticker)}" data-sim="{esc(ticker)}" data-nome="{esc(nome)}" '
            'type="text" inputmode="decimal" autocomplete="off" placeholder="0,00" maxlength="14" '
            f'aria-label="Valor de {esc(nome)} em euros">'
            '</div></div>'
        )
    return (
        '<section id="vista-simulador" hidden aria-label="Simulador de carteira">'
        '<div class="sim-topo"><h2>Simulador de carteira</h2>'
        '<p class="sim-sub">Introduz o valor de cada posição. O gráfico mostra o peso de cada uma no total.</p></div>'
        '<div class="sim-entradas" role="group" aria-label="Valores por posição">' + "".join(linhas) + '</div>'
        '<div class="sim-resultado">'
        '<div class="sim-grafico-col">'
        '<div class="sim-grafico" id="sim-grafico">'
        '<svg class="sim-svg" id="sim-svg" viewBox="0 0 240 240" role="img" '
        'aria-label="Distribuição da carteira por posição">'
        '<circle class="sim-trilho" id="sim-trilho" cx="120" cy="120" r="92"></circle>'
        '<g id="sim-arcos"></g>'
        '</svg>'
        '<div class="sim-centro" id="sim-centro" aria-live="polite">'
        '<span class="sim-centro-rotulo">Património líquido total</span>'
        '<strong class="sim-centro-valor">€ 0,00</strong>'
        '</div></div>'
        '<p class="sim-dica" id="sim-dica">Introduz os valores em cima para ver a distribuição.</p>'
        '<button type="button" class="sim-voltar" id="sim-voltar" hidden>Ver total</button>'
        '</div>'
        '<div class="sim-dist">'
        '<div class="sim-dist-topo"><h3>Distribuição</h3><span>% do total</span></div>'
        '<ul class="sim-lista" id="sim-lista"></ul>'
        '</div>'
        '</div>'
        '</section>'
    )


SIM_JS = r"""
(function(){
'use strict';
var KEY='fin-simulador-v1';
var CORES=['#2c55e6','#3474f2','#3592f0','#2aaef0','#28c4de','#45d4bf','#66d99a'];
var NS='http://www.w3.org/2000/svg';
var pos=[],sel=null,total=0;

function eur(c){
 var p=(c/100).toFixed(2).split('.');
 p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.');
 return '€ '+p.join(',');
}
function pct(c){
 if(!total)return '—';
 if(!c)return '0%';
 var x=c/total*100;
 if(x<0.1)return '<0,1%';
 return x.toFixed(1).replace('.',',')+'%';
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
 var inputs=document.querySelectorAll('#vista-simulador input[data-sim]');
 pos=[];total=0;
 for(var i=0;i<inputs.length;i++){
  var inp=inputs[i],c=centes(inp.value);
  pos.push({ticker:inp.getAttribute('data-sim'),nome:inp.getAttribute('data-nome'),cents:c});
  total+=c;
 }
}
function guardar(){
 var inputs=document.querySelectorAll('#vista-simulador input[data-sim]'),m={};
 for(var i=0;i<inputs.length;i++){
  var v=inputs[i].value.trim();
  if(v)m[inputs[i].getAttribute('data-sim')]=v;
 }
 try{localStorage.setItem(KEY,JSON.stringify(m));}catch(e){}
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
 if(sel!==null&&(!pos[sel]||!pos[sel].cents))sel=null;
 var arcos=document.getElementById('sim-arcos');
 if(!arcos)return;
 arcos.textContent='';
 var ativos=[],i;
 for(i=0;i<pos.length;i++)if(pos[i].cents>0)ativos.push(i);
 var n=ativos.length,gap=3.4,disp=360-n*gap,cursor=gap/2;
 for(i=0;i<n;i++){
  var idx=ativos[i],p=pos[idx],sweep=p.cents/total*disp,d=arco(cursor,cursor+sweep);
  var g=ns('g',{'class':'sim-seg'+(sel===idx?' sel':''),'data-i':idx,role:'button',tabindex:'0','aria-label':p.nome+' ('+p.ticker+'): '+eur(p.cents)+', '+pct(p.cents)});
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
  definirCentro(sp.nome+' ('+sp.ticker+')',eur(sp.cents));
 }else{
  definirCentro('Património líquido total',eur(total));
 }
 var dica=document.getElementById('sim-dica');
 if(dica)dica.textContent=sel!==null?'Toca no mesmo segmento ou em «Ver total» para voltar.':(n?'Toca num segmento para ver o nome e o valor.':'Introduz os valores em cima para ver a distribuição.');
 var voltar=document.getElementById('sim-voltar');
 if(voltar)voltar.hidden=sel===null;
 var lista=document.getElementById('sim-lista');
 if(!lista)return;
 lista.textContent='';
 for(i=0;i<pos.length;i++){
  var q=pos[i];
  var li=document.createElement('li');
  li.className='sim-item'+(sel===i?' sel':'')+(q.cents>0?'':' zero');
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
  var valor=document.createElement('span');
  valor.className='sim-valor';
  valor.textContent=eur(q.cents);
  var pc=document.createElement('span');
  pc.className='sim-pct';
  pc.textContent=pct(q.cents);
  li.appendChild(ponto);
  li.appendChild(nome);
  li.appendChild(valor);
  li.appendChild(pc);
  lista.appendChild(li);
 }
}
function alternar(i){
 if(!pos[i]||!pos[i].cents)return;
 sel=sel===i?null:i;
 render();
}
function iniciarSim(){
 var box=document.getElementById('vista-simulador');
 if(!box)return;
 var inputs=box.querySelectorAll('input[data-sim]'),guardados={};
 try{guardados=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(e){guardados={};}
 for(var i=0;i<inputs.length;i++){
  var t=inputs[i].getAttribute('data-sim');
  if(typeof guardados[t]==='string')inputs[i].value=guardados[t];
  inputs[i].addEventListener('input',function(){guardar();render();});
 }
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
