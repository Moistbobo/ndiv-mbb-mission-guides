"""Gives a guide page's maps the look of the game's tac map. Safe to run again.

    python tac_map.py PAGE SPEC [SPEC ...]      one SPEC for each <svg viewBox> map on the page, in order

    terrain=SRC    draw the picture from SRC/pack.py's terrain() height grid (adds the <image> if there is none)
    contours=SRC   recolour the map's picture and lay SRC's contour lines on it
    recolour       recolour the map's picture
SRC is a mission's src folder, such as ../ndiv_missions/bus_to_sahur/src. A map that already has the look
keeps its symbols; only terrain= redraws its picture, since the other two would recolour it twice."""
import base64,io,os,re,subprocess,sys,tempfile
import numpy as np
from PIL import Image
LOW,HIGH,SHADOW=np.array([13,39,49.]),np.array([27,72,86.]),np.array([6,21,27.])
LINE,WATER=np.array([70,150,178.]),np.array([20,66,104.])
def sample(h,vb,size):
    x0,y0,w,hh=vb; W,H=size
    i=(x0+(np.arange(W)+.5)*w/W)/31.25+512; j=(y0+(np.arange(H)+.5)*hh/H)/31.25+512
    i0,j0=i.astype(int),j.astype(int); a,b=i-i0,(j-j0)[:,None]
    r=lambda J:h[np.ix_(J,i0)]*(1-a)+h[np.ix_(J,i0+1)]*a
    return r(j0)*(1-b)+r(j0+1)*b
def edges(z,step):
    k=np.floor(z/step); e=np.zeros(z.shape,bool)
    e[:-1]|=k[:-1]!=k[1:]; e[:,:-1]|=k[:,:-1]!=k[:,1:]
    e[1:]|=e[:-1].copy(); e[:,1:]|=e[:,:-1].copy()
    return e
def mix(img,colour,alpha): a=alpha[...,None]; return img*(1-a)+colour*a
def contours(img,z,step=7):
    img=mix(img,LINE,edges(z,step)*.38)
    return mix(img,LINE,edges(z,step*4)*.3)
def terrain(h,vb,size):
    z=sample(h,vb,size); px=vb[2]/size[0]
    dy,dx=np.gradient(z,px)
    shade=np.clip(-(dx+dy)*3.5,-1,1)          # lit from the north-west
    t=np.clip((z-10)/90,0,1)
    img=LOW+(HIGH-LOW)*t[...,None]
    img=mix(img,SHADOW,np.clip(-shade,0,1)*.8); img=mix(img,LINE,np.clip(shade,0,1)*.28)
    img=mix(img,WATER,(np.abs(z-14)<.06)*1.)     # the flat hollows, water on the old picture
    img=contours(img,z)
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
def duotone(im,h=None,vb=None):
    g=np.asarray(im.convert("L"),float)/255
    img=np.stack([np.interp(g,[0,.3,.55,1],[c0,c1,c2,c3]) for c0,c1,c2,c3 in((4,14,55,215),(16,44,110,244),(22,56,132,255))],-1)
    if h is not None: img=contours(img,sample(h,vb,im.size))
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))

def num(tag,a): return float(re.search(rf'\b{a}="([^"]+)"',tag).group(1))
def symbol(tag,cls,close):
    x,y,r=num(tag,"cx"),num(tag,"cy"),num(tag,"r")
    if cls=="origin" and not close:
        d=r*1.25; return f'<path d="M{x} {y-d}L{x+d} {y}L{x} {y+d}L{x-d} {y}z" class="spawn"/>'
    if cls=="laser" and r>200: return f'<circle cx="{x}" cy="{y}" r="{r}" class="herd"/>'
    if cls=="laser": return f'<circle cx="{x}" cy="{y}" r="{r*1.3:g}" class="ring"/><circle cx="{x}" cy="{y}" r="{r*.4:g}" class="dot"/>'
    if cls.startswith("pin"): return f'<rect x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" class="{cls}"/>'
    if cls=="me" and close: return f'<rect x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" class="own"/>'
    if cls=="me":
        s=r*.55
        tri="".join(f"M{x+dx*r} {y+dy*r-s/2}l{s/2} {s}h{-s}z" for dx,dy in((0,-.45),(-.45,.35),(.45,.35)))
        return f'<circle cx="{x}" cy="{y}" r="{r*1.5:g}" class="flight"/><path d="{tri}" class="flight"/>'
    return tag
def restyle(svg,mode,h):
    vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',svg).group(1).split()]
    x0,y0,w,hh=vb; close=w<2000; u=w/1000      # u: about one pixel on screen
    done=re.match(r'<svg[^>]*class="tac"',svg)
    found=re.search(r"<image[^>]*>",svg)
    if mode=="terrain" and not found:
        tag=f'<image href="data:image/webp;base64," x="{x0:g}" y="{y0:g}" width="{w:g}" height="{hh:g}"/>'
        at=svg.index("</defs>")+7 if "</defs>" in svg else svg.index(">")+1
        svg=svg[:at]+tag+svg[at:]
    else:
        assert found,"this map has no picture: use terrain=SRC"
        tag=found.group(0)
    new=tag
    if mode=="terrain" or not done:
        data=re.search(r'data:image/\w+;base64,([^"]*)',tag).group(1)
        old=Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB") if data else None
        size=old.size if old else (2400,round(2400*hh/w))
        im=terrain(h,vb,size) if mode=="terrain" else duotone(old,h,vb)
        buf=io.BytesIO(); im.save(buf,"WEBP",quality=72,method=6)
        new=re.sub(r'data:image/[^"]*',"data:image/webp;base64,"+base64.b64encode(buf.getvalue()).decode(),tag)
    if done: return svg.replace(tag,new)
    grid=100 if close else 1000
    lines="".join(f"M{x} {y0:g}v{hh:g}" for x in range(int(x0//grid+1)*grid,int(x0+w),grid))+"".join(f"M{x0:g} {y}h{w:g}" for y in range(int(y0//grid+1)*grid,int(y0+hh),grid))
    svg=svg.replace(tag,new+f'<path class="grid" d="{lines}" style="stroke-width:{u:g}"/>')
    def fort(m):
        x,y,r=num(m.group(1),"cx"),num(m.group(1),"cy"),num(m.group(1),"r")*1.3
        pts=" ".join(f"{x+r*np.sin(k*np.pi/3):.0f},{y-r*np.cos(k*np.pi/3):.0f}" for k in range(6))
        return f'<polygon points="{pts}" class="ring"/><circle cx="{x}" cy="{y}" r="{r*.25:.0f}" class="dot"/><text{m.group(2)} foe-t"'
    svg=re.sub(r'(<circle[^>]*class="pin"/>)<text([^>]*class="(?!pn)[^"]*)"',fort,svg)
    svg=re.sub(r'<circle([^>]*)class="pin"/>(<text[^>]*class="pn"[^>]*>!</text>\s*<text[^>]*class="[^"]*)"',r'<circle\1class="pin foe-pin"/>\2 foe-t"',svg)
    svg=re.sub(r'(<circle[^>]*class="laser"/><text[^>]*class="pn"[^>]*>S</text>\s*<text[^>]*class="[^"]*)"',r'\1 foe-t"',svg)
    # words that name an enemy are red: those right after an enemy's mark or arrow
    svg=re.sub(r'(<(?:circle|line)[^>]*class="(?:origin|laser|foe|cfoe)[^"]*"[^>]*/>\s*<text[^>]*class="[^"]*)"',r'\1 foe-t"',svg)
    svg=re.sub(r'<circle[^>]*class="(origin|laser|me|pin(?: ally| foe-pin)?)"[^>]*/>',lambda m:symbol(m.group(0),m.group(1),close),svg)
    def north(m):
        x,y=num(m.group(0),"x"),num(m.group(0),"y")
        return f'<path d="M{x} {y-150}L{x+70} {y-20}H{x-70}z" class="north"/><text x="{x}" y="{y+200}" class="lb" text-anchor="middle">N</text>'
    svg=re.sub(r'<text[^>]*>N ↑</text>',north,svg)
    def ticks(m):
        t=m.group(0); a,b,y=num(t,"x1"),num(t,"x2"),num(t,"y1"); s=u*6
        return f'<path d="M{a} {y-s}v{2*s}M{a} {y}H{b}M{b} {y-s}v{2*s}" class="{re.search(chr(99)+"lass=.(c?scale).",t).group(1)}"/>'
    svg=re.sub(r'<line[^>]*class="c?scale"[^>]*/>',ticks,svg)
    return svg.replace("<svg ",'<svg class="tac" ',1)

R="#ff3b30";C="#7fdcff";A="#ffb340"
CSS=(f".tac .grid{{fill:none;stroke:#3f8aa6;opacity:.35}}"
f".tac .foe{{stroke:{R};stroke-width:28;stroke-dasharray:130 70}}.tac .foe.late{{stroke-dasharray:60 90}}.tac .cfoe{{stroke:{R};stroke-width:4;stroke-dasharray:12 6}}.tac .f-foe,.tac .dot{{fill:{R}}}"
f".tac .spawn{{fill:#ff3b3050;stroke:{R};stroke-width:30}}.tac .ring{{fill:#ff3b3030;stroke:{R};stroke-width:28}}.tac .origin{{fill:#ff3b3050;stroke:{R};stroke-width:2.5}}"
f".tac .trip{{stroke:{R}}}.tac .ctrip{{stroke:{R};stroke-width:4}}"
f".tac .route,.tac .croute{{stroke:{C};stroke-width:28;stroke-dasharray:110 80}}.tac .croute{{stroke-width:4;stroke-dasharray:12 8}}.tac .f-me{{fill:{C}}}"
f".tac .search{{fill:#7fdcff12;stroke:{C};stroke-width:22}}.tac .flight{{fill:none;stroke:{C};stroke-width:24}}.tac .own{{fill:#7fdcff30;stroke:{C};stroke-width:3}}"
f".tac .squad{{fill:{C}}}.tac .stand{{stroke:{C};stroke-width:4}}.tac .bus{{fill:#7fdcff40;stroke:{C};stroke-width:3}}svg.tac[viewBox^='-5800'] .bus{{stroke-width:30}}"
f".tac .near{{fill:#ffb34014;stroke:{A}}}.tac .pin{{fill:#2a0f10;stroke:{R};stroke-width:30}}.tac .pin.ally{{fill:#0b1d26;stroke:{C}}}"
".tac .scale,.tac .cscale{fill:none;stroke:#cfefff}.tac .scale{stroke-width:24}.tac .cscale{stroke-width:3}.tac .north{fill:#cfefff}"
".frame .tac text{fill:#cfefff;stroke:#06151b;font-weight:600;text-transform:uppercase}.frame .tac .foe-t,.frame .tac .warn{fill:#ff8a7a}.frame .tac .ok{fill:#7fdcff}"
f".frame .tac .pn{{fill:#ff8a7a;stroke:none}}.frame .tac .ally+.pn{{fill:{C}}}.tac .herd{{fill:#ff3b3022;stroke:{R};stroke-width:24;stroke-dasharray:130 80}}"
f".tac .pin.foe-pin{{fill:#2a0f10;stroke:{R}}}.frame .tac .foe-pin+.pn,.frame .tac .herd+.pn{{fill:#ff8a7a}}")

def heights(src):
    # a process each: every mission has its own pack.py and spec.py
    with tempfile.TemporaryDirectory() as d:
        out=os.path.join(d,"h.npy")
        subprocess.run([sys.executable,"-B","-c","import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import pack; np.save(sys.argv[2],pack.terrain()[0])",os.path.abspath(src),out],check=True)
        return np.load(out)

def page(path,specs):
    p=open(path,encoding="utf8",newline="").read()
    svgs=re.findall(r"<svg[^>]*viewBox.*?</svg>",p,re.S)
    assert len(svgs)==len(specs),f"{path} has {len(svgs)} maps, {len(specs)} specs given"
    for svg,spec in zip(svgs,specs):
        mode,_,src=spec.partition("=")
        assert mode in("terrain","contours","recolour") and bool(src)==(mode!="recolour"),spec
        p=p.replace(svg,restyle(svg,mode,heights(src) if src else None))
    assert "\n.frame text{" in p,"the page needs the guides' .frame text style"
    if re.search(r"(?m)^\.tac \.grid\{.*$",p): p=re.sub(r"(?m)^\.tac \.grid\{[^\r\n]*",lambda m:CSS,p,count=1)
    else: p=p.replace("</style>","\n"+CSS+"\n</style>",1)
    open(path,"w",encoding="utf8",newline="").write(p)

page(sys.argv[1],sys.argv[2:])
