/* Tareeqa site script: theme, menu, dropdown, search, filters, share, newsletter, reading UI */
(function(){
"use strict";
var d=document,root=d.documentElement,ROOT=(d.body&&d.body.getAttribute("data-root"))||"";
root.classList.add("js");
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}

/* theme */
var tb=$("#theme");
if(tb)tb.addEventListener("click",function(){var t=root.getAttribute("data-theme")==="dark"?"light":"dark";root.setAttribute("data-theme",t);try{localStorage.setItem("theme",t)}catch(e){}});

/* sticky header shadow */
var hdr=$(".hdr");function onScroll(){if(hdr)hdr.classList.toggle("scrolled",scrollY>8);prog()}
addEventListener("scroll",onScroll,{passive:true});

/* mobile menu */
var mb=$("#menubtn"),nav=$("#nav");
if(mb&&nav)mb.addEventListener("click",function(){var o=nav.classList.toggle("open");mb.setAttribute("aria-expanded",o);d.body.style.overflow=o?"hidden":""});

/* dropdown */
$$(".dd").forEach(function(dd){var b=$(".ddbtn",dd);
  function set(o){dd.classList.toggle("open",o);b.setAttribute("aria-expanded",o)}
  var hov=matchMedia("(hover:hover) and (min-width:861px)"),opened=0;
  b.addEventListener("click",function(e){e.stopPropagation();if(hov.matches&&dd.classList.contains("open")&&Date.now()-opened<600)return;set(!dd.classList.contains("open"))});
  var t;dd.addEventListener("mouseenter",function(){if(!hov.matches)return;clearTimeout(t);if(!dd.classList.contains("open")){opened=Date.now();set(true)}});dd.addEventListener("mouseleave",function(){if(!hov.matches)return;t=setTimeout(function(){set(false)},200)})
  d.addEventListener("click",function(e){if(!dd.contains(e.target))set(false)});
  dd.addEventListener("keydown",function(e){var items=$$(".ddmenu a",dd),i=items.indexOf(d.activeElement);
    if(e.key==="Escape"){set(false);b.focus()}
    else if(e.key==="ArrowDown"){e.preventDefault();set(true);(items[i+1]||items[0]).focus()}
    else if(e.key==="ArrowUp"){e.preventDefault();(items[i-1]||items[items.length-1]).focus()}});
});

/* ---------- search engine */
var IDX=null,loading=null;
function load(){if(IDX)return Promise.resolve(IDX);if(!loading)loading=fetch(ROOT+"search-index.json").then(function(r){return r.json()}).then(function(j){IDX=j;return j});return loading}
var SYN={shanakhti:"cnic",shanakhti_card:"cnic",id:"cnic",idcard:"cnic","i.d":"cnic",bijli:"electricity",light:"electricity",wapda:"electricity",
 sui:"gas",gass:"gas",tax:"fbr",filer:"atl",filers:"atl",return:"fbr",pasport:"passport",passpot:"passport",fees:"fee",kharcha:"fee",qeemat:"fee",
 renew:"renewal",renewel:"renewal",tajdeed:"renewal",bform:"b-form",licence:"license",lisence:"license",driving:"license",gari:"vehicle",car:"vehicle",
 bahar:"overseas",abroad:"overseas",sim:"sims",mobile:"pta",phone:"pta",ehsaas:"bisp",benazir:"bisp",naya:"new",check:"check"};
function norm(s){return String(s||"").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9\s-]/g," ")}
function terms(q){return norm(q).split(/\s+/).filter(function(w){return w.length>1||/\d/.test(w)}).map(function(w){return [w,SYN[w]].filter(Boolean)})}
function score(it,ts){var t=norm(it.t),s=norm(it.s),h=norm(it.h),k=norm(it.k),n=norm(it.n),tot=0,hit=0;
  ts.forEach(function(alts){var best=0;alts.forEach(function(w){var re=new RegExp("(^|[^a-z0-9])"+w.replace(/[-]/g,"\\-"));
    var sc=(re.test(t)?10:t.indexOf(w)>=0?6:0)+(re.test(n)?4:0)+(re.test(s)?3:s.indexOf(w)>=0?1.5:0)+(re.test(h)?2:0)+(k.indexOf(w)>=0?1:0);if(sc>best)best=sc});
    if(best>0)hit++;tot+=best});
  if(!ts.length||hit<ts.length)return 0;var ph=ts.map(function(a){return a[0]}).join(" ");if(ph.length>3&&t.indexOf(ph)>=0)tot+=25;else if(ph.length>3&&(s+" "+k).indexOf(ph)>=0)tot+=10;return tot+5}
function search(q){var ts=terms(q);if(!ts.length||!IDX)return [];return IDX.map(function(it){return {it:it,s:score(it,ts)}}).filter(function(x){return x.s>0}).sort(function(a,b){return b.s-a.s}).filter(function(x,i,arr){return x.s>=arr[0].s*.35}).map(function(x){return x.it})}
function hl(text,q){var out=esc(text);terms(q).forEach(function(a){a.forEach(function(w){if(w.length<2)return;out=out.replace(new RegExp("("+w.replace(/[.*+?^${}()|[\]\\-]/g,"\\$&")+")","ig"),"<mark>$1</mark>")})});return out}
var ICONS={};$$(".ddi .ico").forEach(function(e){var m=e.className.match(/c-(\w+)/);if(m)ICONS[m[1]]=e.innerHTML});
function row(it,q,cls){return '<a class="ri '+(cls||"")+'" role="option" href="'+ROOT+it.u+'"><span class="ico c-'+it.c+'">'+(ICONS[it.c]||"")+'</span><span><strong>'+hl(it.t,q)+'</strong><small>'+esc(it.n)+' · '+hl(it.s,q)+'</small></span></a>'}
function render(box,q,max){var r=search(q);
  if(!q.trim()){box.innerHTML='<div class="rlbl">Latest guides</div>'+IDX.slice(0,5).map(function(it){return row(it,"")}).join("");return}
  if(!r.length){box.innerHTML='<p class="rnone">No guide found for “'+esc(q)+'”. Try a simpler word like <b>CNIC</b>, <b>passport</b>, <b>bill</b> or <b>FBR</b>, or <a href="'+ROOT+'blog.html">browse all guides</a>.</p>';return}
  box.innerHTML=r.slice(0,max).map(function(it,i){return row(it,q,i===0?"act":"")}).join("")+(r.length>max?'<a class="rall" href="'+ROOT+'search.html?q='+encodeURIComponent(q)+'">See all '+r.length+' results</a>':"")}
function keynav(input,box,onEnter){input.addEventListener("keydown",function(e){var items=$$(".ri",box),i=items.findIndex(function(x){return x.classList.contains("act")});
  if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();if(!items.length)return;if(i>=0)items[i].classList.remove("act");i=e.key==="ArrowDown"?(i+1)%items.length:(i-1+items.length)%items.length;items[i].classList.add("act");items[i].scrollIntoView({block:"nearest"})}
  else if(e.key==="Enter"){var a=items[i>=0?i:-1];if(a&&input.value.trim()){e.preventDefault();location.href=a.href}else if(onEnter){onEnter(e)}}})}

/* overlay */
var sov=$("#sov"),sq=$("#sovq"),sr=$("#sovres"),lastFocus;
function openS(q){if(!sov)return;lastFocus=d.activeElement;sov.hidden=false;d.body.style.overflow="hidden";if(q!=null)sq.value=q;sq.focus();load().then(function(){render(sr,sq.value,8)})}
function closeS(){if(!sov||sov.hidden)return;sov.hidden=true;d.body.style.overflow="";if(lastFocus)lastFocus.focus()}
$$("[data-open-search]").forEach(function(b){b.addEventListener("click",function(){openS()})});
$$("[data-close-search]").forEach(function(b){b.addEventListener("click",closeS)});
if(sov){sov.addEventListener("click",function(e){if(e.target===sov)closeS()});
  sq.addEventListener("input",function(){load().then(function(){render(sr,sq.value,8)})});
  keynav(sq,sr,function(){if(sq.value.trim())location.href=ROOT+"search.html?q="+encodeURIComponent(sq.value.trim())})}
d.addEventListener("keydown",function(e){var tag=(e.target.tagName||"").toLowerCase();
  if((e.key==="k"||e.key==="K")&&(e.ctrlKey||e.metaKey)){e.preventDefault();openS()}
  else if(e.key==="/"&&tag!=="input"&&tag!=="textarea"){e.preventDefault();openS()}
  else if(e.key==="Escape"){closeS();if(nav&&nav.classList.contains("open"))mb.click()}});
$$(".shint .chip").forEach(function(c){c.addEventListener("click",function(){sq.value=c.getAttribute("data-q");load().then(function(){render(sr,sq.value,8)});sq.focus()})});

/* hero suggestions */
var hq=$("#hq"),hs=$("#hsug");
if(hq&&hs){var showS=function(){if(!hq.value.trim()){hs.hidden=true;return}load().then(function(){render(hs,hq.value,6);hs.hidden=false})};
  hq.addEventListener("input",showS);hq.addEventListener("focus",function(){load();showS()});
  d.addEventListener("click",function(e){if(!hq.form.contains(e.target))hs.hidden=true});
  keynav(hq,hs)}
$$(".pop .chip").forEach(function(c){c.addEventListener("click",function(){var f=c.closest(".htext,.wrap"),inp=f&&$("input[type=search]",f);var q=c.getAttribute("data-q");
  if(inp&&inp.id==="sq"){inp.value=q;runPage(q);history.replaceState(null,"","?q="+encodeURIComponent(q))}else{location.href=ROOT+"search.html?q="+encodeURIComponent(q)}})});

/* search page */
var res=$("#results"),rc=$("#rcount"),sqp=$("#sq");
function runPage(q){load().then(function(){var r=search(q);
  if(!q.trim()){rc.textContent="Type a word above, or pick a popular search.";res.innerHTML=IDX.slice(0,6).map(card).join("");return}
  rc.textContent=r.length?r.length+" guide"+(r.length>1?"s":"")+" found for “"+q+"”":"No guides found for “"+q+"”. Showing our latest guides instead.";
  res.innerHTML=(r.length?r:IDX.slice(0,6)).map(function(it){return card(it,q)}).join("")})}
function card(it,q){q=q||"";return '<a class="res" href="'+ROOT+it.u+'"><span class="ico lg c-'+it.c+'">'+(ICONS[it.c]||"")+'</span><span><span class="cmeta"><span class="pill c-'+it.c+'">'+esc(it.n)+'</span><span>'+esc(it.d)+'</span></span><h2>'+hl(it.t,q)+'</h2><p>'+hl(it.s,q)+'</p></span></a>'}
if(res&&sqp){var q0=new URLSearchParams(location.search).get("q")||"";sqp.value=q0;runPage(q0);
  $("#sform").addEventListener("submit",function(e){e.preventDefault();var q=sqp.value.trim();history.replaceState(null,"","?q="+encodeURIComponent(q));runPage(q)});
  var tm;sqp.addEventListener("input",function(){clearTimeout(tm);tm=setTimeout(function(){runPage(sqp.value)},180)})}

/* blog filters */
var bg=$("#bgrid");
if(bg){var cat="all",bq=$("#bq"),cards=$$(".card",bg),empty=$("#bempty");
  var per=+bg.getAttribute("data-per")||0,pg=1,pager=$("#pager");
  function apply(keep){if(!keep)pg=1;var q=norm(bq.value).trim(),m=[];cards.forEach(function(c){var ok=(cat==="all"||c.getAttribute("data-cat")===cat)&&(!q||norm(c.textContent).indexOf(q)>=0);if(ok)m.push(c);c.hidden=true});
    var np=per?Math.max(1,Math.ceil(m.length/per)):1;if(pg>np)pg=np;m.forEach(function(c,i){if(!per||(i>=(pg-1)*per&&i<pg*per)){c.hidden=false;c.classList.add("in")}});empty.hidden=m.length>0;
    if(pager){pager.innerHTML="";if(np>1){for(var i=1;i<=np;i++){var b=document.createElement("button");b.type="button";b.textContent=i;b.className="pg"+(i===pg?" on":"");if(i===pg)b.setAttribute("aria-current","page");(function(n){b.addEventListener("click",function(){pg=n;apply(true);bg.scrollIntoView({behavior:"smooth",block:"start"})})})(i);pager.appendChild(b)}}}}
  apply(true);
  $$(".fchip").forEach(function(b){b.addEventListener("click",function(){cat=b.getAttribute("data-filter");$$(".fchip").forEach(function(x){var on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-pressed",on)});apply()})});
  bq.addEventListener("input",apply);
  var hc=location.hash.replace("#","");if(hc){var fb=$('.fchip[data-filter="'+hc+'"]');if(fb)fb.click()}}

/* copy link */
$$("[data-copy]").forEach(function(b){b.addEventListener("click",function(){var u=b.getAttribute("data-copy"),t=$(".cpt",b);
  function ok(){b.classList.add("done");if(t)t.textContent="Copied!";setTimeout(function(){b.classList.remove("done");if(t)t.textContent="Copy link"},2000)}
  if(navigator.share&&matchMedia("(pointer:coarse)").matches){navigator.share({title:d.title,url:u}).catch(function(){});return}
  if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,function(){prompt("Copy this link:",u)});else prompt("Copy this link:",u)})});

/* newsletter (Netlify Forms) */
$$(".nform").forEach(function(f){f.addEventListener("submit",function(e){e.preventDefault();var m=$(".nmsg",f),btn=$("button",f);
  var em=f.email.value.trim();if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)){m.className="nmsg err";m.textContent="Please enter a valid email address.";return}
  btn.disabled=true;m.className="nmsg";m.textContent="Subscribing…";
  fetch("/",{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams(new FormData(f)).toString()})
   .then(function(r){if(!r.ok)throw 0;m.textContent="Shukriya! You are subscribed. We will email you when an important fee changes.";f.reset()})
   .catch(function(){m.className="nmsg err";m.textContent="Sorry, that did not work. Please try again in a minute."})
   .then(function(){btn.disabled=false})})});

/* reading progress + toc highlight */
var bar=$(".progress span"),art=$("#article");
function prog(){if(!bar||!art)return;var r=art.getBoundingClientRect(),h=r.height-innerHeight;bar.style.width=Math.max(0,Math.min(1,-r.top/(h>0?h:1)))*100+"%"}
var tl=$$(".aside .toc a");
if(tl.length&&"IntersectionObserver" in window){var map={};tl.forEach(function(a){map[a.getAttribute("href").slice(1)]=a});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tl.forEach(function(a){a.classList.remove("on")});var a=map[e.target.id];if(a)a.classList.add("on")}})},{rootMargin:"-90px 0px -70% 0px"});
  Object.keys(map).forEach(function(id){var h=d.getElementById(id);if(h)io.observe(h)})}
(function(){var d=$(".tocd");if(!d)return;var mq=window.matchMedia("(max-width:1000px)");if(mq.matches)d.open=false;$$(".tocd a").forEach(function(x){x.addEventListener("click",function(){if(mq.matches)d.open=false})})})();

/* reveal on scroll */
if("IntersectionObserver" in window){var ro=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");ro.unobserve(e.target)}})},{rootMargin:"0px 0px -40px 0px"});
  $$(".reveal").forEach(function(el,i){el.style.transitionDelay=(i%3)*60+"ms";ro.observe(el)})}else{$$(".reveal").forEach(function(el){el.classList.add("in")})}
onScroll();
})();
/* hero light rays (original canvas animation) */
(function(){var c=document.getElementById('rays');if(!c||!c.getContext)return;
var x=c.getContext('2d'),W,H,D=Math.min(window.devicePixelRatio||1,2),N=70,R=[],run=true,t0=performance.now();
var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
var cols=[[31,181,122],[94,227,166],[80,140,255],[126,226,180],[170,120,255]];
function sz(){var r=c.getBoundingClientRect();W=r.width;H=r.height;c.width=W*D;c.height=H*D;x.setTransform(D,0,0,D,0,0)}
for(var i=0;i<N;i++)R.push({a:-Math.PI*0.95+Math.random()*Math.PI*0.9,w:0.004+Math.random()*0.018,s:(Math.random()-.5)*0.00012,p:Math.random()*6.28,v:0.4+Math.random()*1.2,c:cols[i%cols.length],l:0.55+Math.random()*0.6});
function draw(now){var t=now-t0;x.clearRect(0,0,W,H);var ox=W*0.72,oy=H*1.02,L=Math.hypot(W,H);
x.globalCompositeOperation='lighter';
for(var i=0;i<N;i++){var r=R[i],a=r.a+Math.sin(t*0.00025*r.v+r.p)*0.06+t*r.s,al=0.10+0.12*(0.5+0.5*Math.sin(t*0.0011*r.v+r.p)),len=L*r.l;
var g=x.createLinearGradient(ox,oy,ox+Math.cos(a)*len,oy+Math.sin(a)*len);
g.addColorStop(0,'rgba('+r.c+','+(al*1.6)+')');g.addColorStop(.5,'rgba('+r.c+','+al+')');g.addColorStop(1,'rgba('+r.c+',0)');
x.fillStyle=g;x.beginPath();x.moveTo(ox,oy);x.lineTo(ox+Math.cos(a-r.w)*len,oy+Math.sin(a-r.w)*len);x.lineTo(ox+Math.cos(a+r.w)*len,oy+Math.sin(a+r.w)*len);x.closePath();x.fill()}
var cg=x.createRadialGradient(ox,oy,0,ox,oy,H*0.6);cg.addColorStop(0,'rgba(180,255,220,.35)');cg.addColorStop(1,'rgba(31,181,122,0)');x.fillStyle=cg;x.fillRect(0,0,W,H);
x.globalCompositeOperation='source-over';if(run&&!rm)requestAnimationFrame(draw)}
sz();addEventListener('resize',sz);
if('IntersectionObserver'in window)new IntersectionObserver(function(e){var v=e[0].isIntersecting;if(v&&!run){run=true;requestAnimationFrame(draw)}run=v}).observe(c);
document.addEventListener('visibilitychange',function(){if(!document.hidden&&!run){run=true;requestAnimationFrame(draw)}else if(document.hidden)run=false});
requestAnimationFrame(draw)})();
