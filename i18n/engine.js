(function(){
const LANGS=[["en","English"],["zh-Hans","简体中文"],["zh-Hant","繁體中文"],["ja","日本語"],["vi","Tiếng Việt"],["de","Deutsch"],["es","Español"],["fr","Français (France)"],["fr_CA","Français (Québec)"],["ko","한국어"],["pl","Polski"],["pt_BR","Português (Brasil)"],["ru","Русский"],["uk","Українська"]];
const bar=document.createElement("div");bar.className="langs";
const THEMES=[["", "Default"], ["melitta", "Melitta Magenta"], ["shiori", "Shiori Sage"], ["runnen", "Runnen Ranger Green"], ["brick", "Brick Khaki"], ["tyler", "Tyler Tangerine"], ["triple-t", "Triple T Timber"]];
// the theme is shared by every page. A guide with its own #palette picker already saves to the same key
const own=document.getElementById("palette"),theme=own||document.createElement("select");
if(!own){theme.id="palette";for(const [v,t] of THEMES)theme.add(new Option(t,v));
const label=document.createElement("label");label.append("Theme ",theme);bar.append(label);
theme.addEventListener("change",()=>{paint(theme.value);try{localStorage.setItem("bts-theme",theme.value)}catch(e){}})}
function paint(v){const r=document.documentElement;v?r.dataset.palette=v:delete r.dataset.palette;theme.value=v}
function saved(){let v="";try{v=localStorage.getItem("bts-theme")||""}catch(e){}paint(THEMES.some(t=>t[0]===v)?v:"")}
saved();
const tabs=document.querySelector(".tabs");if(tabs)tabs.append(bar);else document.querySelector("main").prepend(bar);
const norm=s=>s.replace(/\s+/g," ").trim(),nodes=[],attrs=[];
const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
for(let n;(n=walk.nextNode());){if(n.parentElement.closest("script,style"))continue;const k=norm(n.data);if(STRINGS[k])nodes.push([n,n.data,k])}
for(const el of document.querySelectorAll("[alt],[aria-label]"))for(const a of["alt","aria-label"]){const k=norm(el.getAttribute(a)||"");if(STRINGS[k])attrs.push([el,a,el.getAttribute(a),k])}
const title=document.title,pick=document.createElement("select");pick.setAttribute("aria-label","Language");
for(const [code,label] of LANGS){const o=new Option(label,code);o.lang=code;pick.add(o)}
pick.addEventListener("change",()=>{try{localStorage.setItem("guide-lang",pick.value)}catch(e){}set(pick.value)});bar.append(pick);
function set(code){const i=LANGS.findIndex(l=>l[0]===code)-1;document.documentElement.lang=code.replace("_","-");
const tr=(raw,k)=>i<0?raw:raw.match(/^\s*/)[0]+STRINGS[k][i]+raw.match(/\s*$/)[0];
for(const [n,raw,k] of nodes)n.data=tr(raw,k);for(const [el,a,raw,k] of attrs)el.setAttribute(a,tr(raw,k));
document.title=STRINGS[norm(title)]&&i>=0?STRINGS[norm(title)][i]:title;
pick.value=code}
function first(){const has=c=>LANGS.some(l=>l[0]===c),q=new URLSearchParams(location.search).get("lang");if(has(q))return q;
try{const v=localStorage.getItem("guide-lang");if(has(v))return v}catch(e){}
const n=(navigator.language||"").toLowerCase();if(n.startsWith("ja"))return"ja";if(n.startsWith("ko"))return"ko";if(n.startsWith("vi"))return"vi";if(n.startsWith("de"))return"de";if(n.startsWith("es"))return"es";if(n.startsWith("pl"))return"pl";if(n.startsWith("pt"))return"pt_BR";if(n.startsWith("ru"))return"ru";if(n.startsWith("uk"))return"uk";if(n.startsWith("fr"))return/^fr[-_]ca\b/.test(n)?"fr_CA":"fr";if(n.startsWith("zh"))return/hant|tw|hk|mo/.test(n)?"zh-Hant":"zh-Hans";return"en"}
set(first());
// a page restored by the back button still shows the choices it was left with
addEventListener("pageshow",e=>{if(e.persisted){saved();set(first())}});
})();
