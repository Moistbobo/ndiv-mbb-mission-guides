// The "Mark as completed" box at the end of a guide. It shares its list with story/index.html
(function(){
const KEY="ndiv-completed",CHEERED="ndiv-cheered",cheer=new Audio(new URL("cheer.mp3",document.currentScript.src));
const boxes=[...document.querySelectorAll(".finish input")];
function load(k){try{const v=JSON.parse(localStorage.getItem(k));return Array.isArray(v)?v:[]}catch(e){return[]}}
function save(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
function read(){const done=load(KEY);for(const b of boxes)b.checked=done.includes(b.dataset.id)}
function confetti(){
if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;
const c=document.createElement("canvas"),g=c.getContext("2d"),w=c.width=innerWidth,h=c.height=innerHeight;
c.className="confetti";c.style.cssText="position:fixed;inset:0;pointer-events:none;z-index:99";document.body.append(c);
const bits=Array.from({length:180},(_,i)=>({x:i%2?w:0,y:h*.85,vx:(i%2?-1:1)*(2+Math.random()*w/110),vy:-(6+Math.random()*h/55),
a:Math.random()*6,s:6+Math.random()*7,c:["#f2bc2f","#ff5fa8","#5cc8ff","#7ddb8a","#ff7a4d","#b79cf0"][(i>>1)%6]}));
let start,last;
requestAnimationFrame(function frame(now){start??=now;const f=Math.min(3,(now-(last??now))/16.7);last=now;g.clearRect(0,0,w,h);
for(const p of bits){p.vx*=.985**f;p.vy=p.vy*.98**f+.32*f;p.x+=p.vx*f;p.y+=p.vy*f;p.a+=.15*f;
g.save();g.translate(p.x,p.y);g.rotate(p.a);g.fillStyle=p.c;g.fillRect(-p.s/2,-p.s/4,p.s,p.s/2*Math.abs(Math.cos(p.a*2))+1);g.restore()}
if(now-start<4000)requestAnimationFrame(frame);else c.remove()})}
for(const b of boxes)b.addEventListener("change",()=>{const id=b.dataset.id,done=load(KEY).filter(x=>x!==id);if(b.checked)done.push(id);save(KEY,done);
const had=load(CHEERED);if(!b.checked||had.includes(id))return;
save(CHEERED,[...had,id]);cheer.play().catch(()=>{});confetti()});
document.head.insertAdjacentHTML("beforeend","<style>.finish{display:flex;flex-wrap:wrap;align-items:center;margin:40px 0 0;padding:18px 20px;border:2px solid var(--bus);border-radius:12px}.finish:has(:checked){background:color-mix(in srgb,var(--bus) 18%,transparent)}.finish label{display:flex;align-items:center;gap:12px;font:700 24px var(--d);cursor:pointer}.finish input{width:28px;height:28px;margin:0;accent-color:var(--bus);cursor:pointer}.next-mission{display:block;margin-top:12px;padding:14px 20px;border-radius:12px;text-align:center;font:700 24px var(--d);letter-spacing:.04em;text-decoration:none;background:var(--bus);color:#1d1a10}a.next-mission:hover{filter:brightness(1.1)}span.next-mission{background:none;border:2px dashed var(--dim);color:var(--dim)}</style>");
addEventListener("pageshow",read);addEventListener("storage",read);read();
})();
