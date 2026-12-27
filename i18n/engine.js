(function(){
const LANGS=[["en","EN","en"],["zh-Hans","简体","zh-Hans"],["zh-Hant","繁體","zh-Hant"],["ja","日本語","ja"]];
const norm=s=>s.replace(/\s+/g," ").trim(),nodes=[],attrs=[];
const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
for(let n;(n=walk.nextNode());){if(n.parentElement.closest("script,style"))continue;const k=norm(n.data);if(STRINGS[k])nodes.push([n,n.data,k])}
for(const el of document.querySelectorAll("[alt],[aria-label]"))for(const a of["alt","aria-label"]){const k=norm(el.getAttribute(a)||"");if(STRINGS[k])attrs.push([el,a,el.getAttribute(a),k])}
const title=document.title,bar=document.createElement("div");bar.className="langs";bar.setAttribute("role","group");bar.setAttribute("aria-label","Language");
for(const [code,label] of LANGS){const b=document.createElement("button");b.type="button";b.textContent=label;b.lang=code;b.dataset.lang=code;b.addEventListener("click",()=>{try{localStorage.setItem("guide-lang",code)}catch(e){}set(code)});bar.append(b)}
const tabs=document.querySelector(".tabs");if(tabs)tabs.append(bar);else document.querySelector("main").prepend(bar);
function set(code){const i=LANGS.findIndex(l=>l[0]===code)-1;document.documentElement.lang=code;
const tr=(raw,k)=>i<0?raw:raw.match(/^\s*/)[0]+STRINGS[k][i]+raw.match(/\s*$/)[0];
for(const [n,raw,k] of nodes)n.data=tr(raw,k);for(const [el,a,raw,k] of attrs)el.setAttribute(a,tr(raw,k));
document.title=STRINGS[norm(title)]&&i>=0?STRINGS[norm(title)][i]:title;
for(const b of bar.children)b.setAttribute("aria-pressed",b.dataset.lang===code)}
function first(){const has=c=>LANGS.some(l=>l[0]===c),q=new URLSearchParams(location.search).get("lang");if(has(q))return q;
try{const v=localStorage.getItem("guide-lang");if(has(v))return v}catch(e){}
const n=(navigator.language||"").toLowerCase();if(n.startsWith("ja"))return"ja";if(n.startsWith("zh"))return/hant|tw|hk|mo/.test(n)?"zh-Hant":"zh-Hans";return"en"}
set(first());
})();
