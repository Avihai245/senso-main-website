(function(){
var d=document;
function q(s,r){return(r||d).querySelector(s)}
function qa(s,r){return[].slice.call((r||d).querySelectorAll(s))}

/* menu: close on choice, outside tap and Escape; remember a language choice */
var m=q('.sn-menu'),lang=q('.sn-top .sn-lang');
if(m){
 qa('a',m).forEach(function(a){a.addEventListener('click',function(){m.open=false;
  if(a.lang){try{localStorage.setItem('senso.site.lang',a.lang)}catch(e){}}})});
 d.addEventListener('click',function(e){if(m.open&&!m.contains(e.target))m.open=false});
 d.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.open){m.open=false;q('summary',m).focus()}});
 m.addEventListener('toggle',function(){if(m.open&&lang)lang.open=false});
 if(lang)lang.addEventListener('toggle',function(){if(lang.open)m.open=false});
}

/* hero demo: class group and private chat take turns; a tap picks one and stops the turns */
var tabs=qa('.sn-swt button'),sc=qa('.sn-scs>.sn-gap'),cur=0,auto=true;
function show(i){cur=i;
 sc.forEach(function(s,k){s.classList.toggle('off',k!==i)});
 tabs.forEach(function(t,k){t.setAttribute('aria-pressed',String(k===i))})}
tabs.forEach(function(t,k){t.addEventListener('click',function(){auto=false;show(k)})});
var first=sc[0]&&q('.km.m1',sc[0]);
if(first&&sc.length>1)first.addEventListener('animationiteration',function(e){if(auto&&e.target===first)show((cur+1)%sc.length)});

/* campaign match: ?topic=bullying (exclusion, bullying, strangers, harassment, distress)
   puts that word first in the headline, so the page opens on the promise of the ad */
var topic='';
try{topic=(new URLSearchParams(location.search).get('topic')||'').toLowerCase()}catch(e){}
var order=['exclusion','bullying','strangers','harassment','distress'],k=order.indexOf(topic);
if(k>0){var w=qa('.sn-rot .w'),tx=w.map(function(x){return x.textContent});
 if(tx.length===order.length)w.forEach(function(x,i){x.textContent=tx[(i+k)%tx.length]})}
if(sc.length>1&&(topic==='bullying'||topic==='harassment'))show(1);

/* the cost of not knowing: on a phone, two figures first and the rest on tap */
var c=q('.sn-cost'),b=q('.sn-morebtn');
if(c&&b){c.classList.add('clip');
 b.addEventListener('click',function(){var open=c.classList.contains('clip');
  c.classList.toggle('clip',!open);c.classList.toggle('unclip',open);
  b.setAttribute('aria-expanded',String(open));
  q('span',b).textContent=open?b.getAttribute('data-less'):b.getAttribute('data-more')})}
})();
