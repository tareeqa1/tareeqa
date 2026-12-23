/* Google Analytics 4, loaded only when the visitor's choice allows it.
   Europe (by time zone): ask first, load nothing from Google until "Allow".
   Elsewhere: on by default, can be turned off on the privacy policy page. */
(function(){
"use strict";
var d=document,w=window,me=d.currentScript,ID=me.getAttribute("data-ga"),KEY="analytics",loaded=false;
/* EEA, UK and Switzerland: Google also applies "denied" by location, in case the time zone is wrong */
var REGIONS="AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO GB CH".split(" ");
var memo=null;
function saved(){try{return localStorage.getItem(KEY)||memo}catch(e){return memo}}
function save(v){memo=v;try{localStorage.setItem(KEY,v)}catch(e){}}
function europe(){
  try{return /^(Europe\/|Atlantic\/(Reykjavik|Canary|Madeira|Azores|Faroe)|Asia\/(Nicosia|Famagusta)|Arctic\/)/.test(Intl.DateTimeFormat().resolvedOptions().timeZone||"Europe/")}
  catch(e){return true}
}
function allowed(){var s=saved();if(s)return s==="granted";return !navigator.globalPrivacyControl&&!europe()}

/* Drop the query except campaign tags. Google's script reads the real address bar and ignores a
   page_location override on its automatic page view, so the address itself is cleaned first.
   The search page has no tag, and its referrer meta tag hides its query from the next page. */
function clean(u){
  try{var x=new URL(u),q=new URLSearchParams();
    x.searchParams.forEach(function(v,k){if(/^(utm_\w+|gclid|fbclid)$/.test(k))q.append(k,v)});
    x.search=q.toString();return x.href}catch(e){return u}
}
function gtag(){w.dataLayer.push(arguments)}
function load(){
  w["ga-disable-"+ID]=false;
  if(loaded||location.hostname!==me.getAttribute("data-host"))return; /* no data from previews or local builds */
  loaded=true;
  var url=clean(location.href);if(url!==location.href)history.replaceState(history.state,"",url);
  w.dataLayer=w.dataLayer||[];
  var no={ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"};
  gtag("consent","default",Object.assign({analytics_storage:"granted"},no));
  gtag("consent","default",Object.assign({analytics_storage:"denied",region:REGIONS},no));
  if(saved()==="granted")gtag("consent","update",{analytics_storage:"granted"});
  gtag("js",new Date());
  gtag("config",ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
  var s=d.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+ID;d.head.appendChild(s);
}
function stop(){
  w["ga-disable-"+ID]=true;
  d.cookie.split(";").forEach(function(c){var n=c.split("=")[0].trim();
    if(/^_ga(_|$)/.test(n))["",";domain="+location.hostname].forEach(function(dom){d.cookie=n+"=;path=/;max-age=0"+dom})});
}
var bar;
function choose(v){
  save(v);
  if(v==="granted"){if(loaded)gtag("consent","update",{analytics_storage:"granted"});load()}else stop();
  if(bar){bar.remove();bar=null}
  status();
}
function ask(){
  bar=d.createElement("section");bar.className="cbar";bar.setAttribute("aria-label","Analytics cookies");
  bar.innerHTML='<p>May we use Google Analytics cookies to see which guides are useful? No advertising. <a href="'+(d.body.getAttribute("data-root")||"")+'privacy-policy.html#analytics">Privacy policy</a></p><div><button class="btn ghost sm" type="button" data-analytics="denied">No thanks</button><button class="btn ghost sm" type="button" data-analytics="granted">Allow</button></div>';
  d.body.appendChild(bar);
}
function status(){
  var p=d.getElementById("gastatus");if(!p)return;
  p.textContent="Google Analytics is "+(allowed()?"on":"off")+" in this browser.";
}
d.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-analytics]");if(b)choose(b.getAttribute("data-analytics"))});
if(allowed())load();else{stop();if(!saved()&&!navigator.globalPrivacyControl)ask()}
status();
})();
