"""JavaScript da página (separado do CSS para manter os ficheiros pequenos)."""
from __future__ import annotations

JS = r"""
(function(){try{var t=localStorage.getItem('tema');if(t==='claro'||t==='escuro'){document.documentElement.setAttribute('data-tema',t);}}catch(e){}
function icone(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;var b=document.querySelector('.tema-btn');b.textContent=escuro?'\u2600\uFE0E':'\u263D';b.setAttribute('aria-label',escuro?'Mudar para modo claro':'Mudar para modo escuro');}
window.addEventListener('DOMContentLoaded',function(){icone();document.querySelector('.tema-btn').addEventListener('click',function(){var d=document.documentElement.getAttribute('data-tema');var escuro=d?d==='escuro':window.matchMedia('(prefers-color-scheme: dark)').matches;var novo=escuro?'claro':'escuro';document.documentElement.setAttribute('data-tema',novo);try{localStorage.setItem('tema',novo);}catch(e){}icone();});});})();
(function(){
function ler(k,d){try{var v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}}
function lista(k){try{var v=JSON.parse(localStorage.getItem(k)||'[]');return Array.isArray(v)?v:[]}catch(e){return []}}
function guardarLista(k,a){try{localStorage.setItem(k,JSON.stringify(a.slice(-400)))}catch(e){}}
function href(a){var l=a.querySelector('h3 a');return l?l.getAttribute('href'):''}
var f='tudo',s='',emp='',ocultar=false,ess=false,gl={};
function abrirSheet(tit,txt){var sh=document.getElementById('termo-sheet');if(!sh)return;var a=document.getElementById('termo-titulo'),b=document.getElementById('termo-texto');if(a)a.textContent=tit;if(b)b.textContent=txt;sh.hidden=false;}
function aplicar(){
 var arts=document.querySelectorAll('article.noticia'),porLer=0,nGuarda=0,nMa=0,temSetor={},temEmp={};
 for(var i=0;i<arts.length;i++){
  var a=arts[i],lida=a.classList.contains('lida'),guarda=a.classList.contains('guardada');
  if(a.getAttribute('data-ma')==='1')nMa++;
  var okR=f==='tudo'||(f==='guardados'?guarda:(f==='portefolio'?a.getAttribute('data-portfolio')==='1':(f==='ma'?a.getAttribute('data-ma')==='1':a.getAttribute('data-regiao')===f)));
  var secs=(a.getAttribute('data-setores')||'').split('|'),okS=!s||secs.indexOf(s)>=0;
  var emps=(a.getAttribute('data-empresas')||'').split('|'),okE=!emp||emps.indexOf(emp)>=0;
  if(guarda)nGuarda++;
  if(okR&&okE){for(var q=0;q<secs.length;q++){if(secs[q])temSetor[secs[q]]=1}}
  if(okR&&okS){for(var w=0;w<emps.length;w++){if(emps[w])temEmp[emps[w]]=1}}
  a.hidden=!(okR&&okS&&okE&&!(ocultar&&lida));
  if(okR&&okS&&okE&&!lida)porLer++;
 }
 if(s&&!temSetor[s]){s='';aplicar();return}
 if(emp&&!temEmp[emp]){emp='';aplicar();return}
 if(f==='ma'&&!nMa){f='tudo';aplicar();return}
 var sec=document.querySelectorAll('section.tema');
 for(var j=0;j<sec.length;j++){var sc=sec[j],vis=sc.querySelectorAll('article.noticia:not([hidden])').length;sc.hidden=vis===0;var sm=sc.querySelector('h2 small');if(sm)sm.textContent=vis}
 var links=document.querySelectorAll('nav.temas a');
 for(var k=0;k<links.length;k++){var alvo=document.querySelector(links[k].getAttribute('href'));if(alvo)links[k].hidden=alvo.hidden}
 var bs=document.querySelectorAll('.filtros-regiao button');
 for(var m=0;m<bs.length;m++){var bf=bs[m],pres=bf.getAttribute('data-preset-setor'),filt=bf.getAttribute('data-filtro');
  if(filt==='guardados')bf.textContent='\u2605 Guardados'+(nGuarda?' ('+nGuarda+')':'');
  if(filt==='ma'){bf.hidden=!nMa;if(nMa)bf.textContent='Fus\u00f5es & aquisi\u00e7\u00f5es ('+nMa+')'}
  var pr=filt===f;if(pres)pr=pr&&s===pres;bf.setAttribute('aria-pressed',pr?'true':'false')}
 var ss=document.querySelectorAll('.filtros-setor button');
 for(var n=0;n<ss.length;n++){var bt=ss[n],st=bt.getAttribute('data-setor');if(st)bt.hidden=!temSetor[st];bt.setAttribute('aria-pressed',st===s?'true':'false')}
 var es=document.querySelectorAll('.filtros-empresa button');
 for(var p=0;p<es.length;p++){var be=es[p],et=be.getAttribute('data-empresa');if(et)be.hidden=!temEmp[et];be.setAttribute('aria-pressed',et===emp?'true':'false')}
 var ob=document.querySelector('.ocultar-lidas');if(ob)ob.setAttribute('aria-pressed',ocultar?'true':'false');
 var eb=document.querySelector('.essencial-btn');if(eb)eb.setAttribute('aria-pressed',ess?'true':'false');
 document.body.classList.toggle('essencial',ess);
 var pl=document.querySelector('.por-ler');if(pl)pl.textContent=porLer?porLer+' por ler':'Tudo lido';
}
function tempo(){
 var ts=document.querySelectorAll('article.noticia time'),agora=Date.now();
 for(var i=0;i<ts.length;i++){var el=ts[i],d=Date.parse(el.getAttribute('datetime'));if(isNaN(d))continue;var m=Math.floor((agora-d)/60000);if(m<0)m=0;
  if(m<1)el.textContent='agora';else if(m<60)el.textContent='h\u00e1 '+m+' min';else if(m<1440)el.textContent='h\u00e1 '+Math.floor(m/60)+' h'}
}
function iniciar(){
 var lidas=lista('lidas'),gu=lista('guardados'),arts=document.querySelectorAll('article.noticia');
 for(var i=0;i<arts.length;i++){var a=arts[i],h=href(a);
  if(lidas.indexOf(h)>=0)a.classList.add('lida');
  if(gu.indexOf(h)>=0){a.classList.add('guardada');var gb=a.querySelector('.guardar');if(gb){gb.setAttribute('aria-pressed','true');gb.textContent='\u2605 Guardado'}}}
 f=ler('filtro','tudo');if(!document.querySelector('.filtros-regiao button[data-filtro="'+f+'"]'))f='tudo';
 s=ler('setor','');var existe=false,sbs=document.querySelectorAll('.filtros-setor button');
 for(var j=0;j<sbs.length;j++){if(sbs[j].getAttribute('data-setor')===s)existe=true}
 if(!existe)s='';
 emp=ler('empresa','');var exE=false,ebs=document.querySelectorAll('.filtros-empresa button');
 for(var q=0;q<ebs.length;q++){if(ebs[q].getAttribute('data-empresa')===emp)exE=true}
 if(!exE)emp='';
 ocultar=ler('ocultarLidas','0')==='1';ess=ler('essencial','0')==='1';
 try{var gd=document.getElementById('glossario-dados');if(gd)gl=JSON.parse(gd.textContent)||{}}catch(e){gl={}}
 aplicar();tempo();setInterval(tempo,60000);
 document.addEventListener('click',function(e){
  var t=e.target;if(!t||!t.closest)return;
  var vb=t.closest('[data-vista]');
  if(vb){var vv=vb.getAttribute('data-vista')||'noticias',vistas=['noticias','portefolio','simulador','carteira'];if(vistas.indexOf(vv)<0)vv='noticias';var vok=false;for(var vi=0;vi<vistas.length;vi++){var ve=document.getElementById('vista-'+vistas[vi]);if(ve){ve.hidden=vistas[vi]!==vv;if(vistas[vi]===vv)vok=true;}}if(vok){document.body.classList.toggle('ver-portfolio',vv==='portefolio');document.body.classList.toggle('ver-simulador',vv==='simulador');document.body.classList.toggle('ver-carteira',vv==='carteira');var vbs=document.querySelectorAll('.vistas button');for(var vj=0;vj<vbs.length;vj++){vbs[vj].setAttribute('aria-pressed',vbs[vj].getAttribute('data-vista')===vv?'true':'false');}window.scrollTo(0,0);}return}
  var tm=t.closest('button.termo');
  if(tm){var tt=tm.getAttribute('data-termo')||'';abrirSheet(tt,gl[tt]||gl[tt.toLowerCase()]||'');return}
  var dv=t.closest('.dv-mes');
  if(dv){abrirSheet('Dividendos em '+(dv.getAttribute('data-mes')||''),dv.getAttribute('data-nomes')||'');return}
  var tf=t.closest('.termo-fechar');
  if(tf||t.id==='termo-sheet'){var sh=document.getElementById('termo-sheet');if(sh)sh.hidden=true;return}
  var tk=t.closest('button.ticker');
  if(tk&&tk.closest('article.noticia')){e.preventDefault();var te=tk.getAttribute('data-empresa')||'';emp=(emp===te?'':te);try{localStorage.setItem('empresa',emp)}catch(err){}aplicar();return}
  var g=t.closest('button.guardar');
  if(g){var ca=g.closest('article.noticia');if(!ca)return;e.preventDefault();var hl=href(ca),arr=lista('guardados'),ix=arr.indexOf(hl);
   if(ix>=0){arr.splice(ix,1);ca.classList.remove('guardada');g.setAttribute('aria-pressed','false');g.textContent='\u2606 Guardar'}else{arr.push(hl);guardarLista('guardados',arr);ca.classList.add('guardada');g.setAttribute('aria-pressed','true');g.textContent='\u2605 Guardado'}
   aplicar();return}
  var o=t.closest('button.ocultar-lidas');
  if(o){ocultar=!ocultar;try{localStorage.setItem('ocultarLidas',ocultar?'1':'0')}catch(err){}aplicar();return}
  var ex=t.closest('button.essencial-btn');
  if(ex){ess=!ess;try{localStorage.setItem('essencial',ess?'1':'0')}catch(err){}aplicar();return}
  var mt=t.closest('button.marcar-todas');
  if(mt){var ls=lista('lidas'),vs=document.querySelectorAll('article.noticia:not([hidden])');
   for(var k=0;k<vs.length;k++){var hh=href(vs[k]);if(hh&&ls.indexOf(hh)<0){ls.push(hh);vs[k].classList.add('lida')}}
   guardarLista('lidas',ls);aplicar();return}
  var lk=t.closest('article.noticia a');
  if(lk){var card=lk.closest('article.noticia');if(!card)return;var hc=href(card),ll=lista('lidas');if(hc&&ll.indexOf(hc)<0){ll.push(hc);guardarLista('lidas',ll);card.classList.add('lida');aplicar()}return}
  var fb=t.closest('.filtros-regiao button');
  if(fb){var ps=fb.getAttribute('data-preset-setor');if(ps){s=ps;try{localStorage.setItem('setor',s)}catch(err){}}f=fb.getAttribute('data-filtro');try{localStorage.setItem('filtro',f)}catch(err){}aplicar();return}
  var sb=t.closest('.filtros-setor button');
  if(sb){s=sb.getAttribute('data-setor')||'';try{localStorage.setItem('setor',s)}catch(err){}aplicar();return}
  var be=t.closest('.filtros-empresa button');
  if(be){emp=be.getAttribute('data-empresa')||'';try{localStorage.setItem('empresa',emp)}catch(err){}aplicar();return}
 });
}
window.addEventListener('DOMContentLoaded',iniciar);
})();
"""
