import json, subprocess, sys, os, shutil
import numpy as np, soundfile as sf, difflib, re
HOME=os.environ.get('REEL_HOME',os.path.expanduser('~/reelwork')); HERE=os.path.dirname(os.path.abspath(__file__))

from kokoro_onnx import Kokoro

SPEC=json.load(open(sys.argv[1])); OUT=sys.argv[2]
os.makedirs(OUT+"/assets",exist_ok=True); os.makedirs(OUT+"/node_modules/gsap/dist",exist_ok=True)
shutil.copy(HOME+"/node_modules/gsap/dist/gsap.min.js",OUT+"/node_modules/gsap/dist/gsap.min.js")
for f in ("hyperframes.json","meta.json","package.json"):
    shutil.copy(HERE+"/"+f,OUT+"/"+f)
VOICE=SPEC.get("voice","af_bella"); SPEED=SPEC.get("speed",1.12)
k=Kokoro(HOME+"/models/kokoro.onnx",HOME+"/models/voices.bin")
W=130  # seam travel px (~12% of 1080)
def energize(a,b):
    subprocess.run(["ffmpeg","-v","error","-y","-i",a,"-af","acompressor=threshold=-20dB:ratio=2:attack=10:release=120,loudnorm=I=-16:TP=-1.5:LRA=9",b],check=True)

E=0.0; beats=[]
def chunks(text):
    out=[]
    for ph in re.findall(r"[^,.?!]+[,.?!]*[\"']?",text):
        ph=ph.strip()
        if not ph: continue
        w=ph.split()
        if len(w)>4:
            n=-(-len(w)//4); size=-(-len(w)//n)
            out+=[" ".join(w[i:i+size]) for i in range(0,len(w),size)]
        else: out.append(ph)
    return out
def trim(a,thr=0.012):
    idx=np.where(np.abs(a)>thr)[0]
    return a[idx[0]:idx[-1]+1] if len(idx) else a
def clauses(text):
    return [c.strip() for c in re.findall(r"[^,.?!]+[,.?!]*",text) if c.strip()]
def syl(w): return max(1,len(re.findall(r"[aeiouy]+",w.lower())))+0.3
def split_pages(words):
    if len(words)<=4: return [words]
    n=-(-len(words)//4); size=-(-len(words)//n)
    return [words[i:i+size] for i in range(0,len(words),size)]
for i,b in enumerate(SPEC["beats"]):
    sr=24000; parts=[]; cur=0; pages=[]
    for c in clauses(b["voice"]):
        a,sr=k.create(c,voice=VOICE,speed=SPEED,lang="en-us"); a=trim(a); cd=len(a)/sr
        ws=c.split(); wt=np.array([syl(w) for w in ws],float); cum=np.concatenate([[0],np.cumsum(wt)])/wt.sum()
        idx=0
        for pw in split_pages(ws):
            st=cur/sr+cum[idx]*cd; en=cur/sr+cum[idx+len(pw)]*cd
            pages.append(dict(text=" ".join(pw),start=st,dur=en-st)); idx+=len(pw)
        parts.append(a); gap=0.16 if c[-1] in "?!." else 0.07
        parts.append(np.zeros(int(gap*sr),dtype=a.dtype)); cur+=len(a)+int(gap*sr)
    audio=np.concatenate(parts)
    raw=f"{OUT}/assets/raw{i}.wav"; fin=f"{OUT}/assets/vo{i}.wav"
    sf.write(raw,audio,sr); energize(raw,fin)
    d=sf.info(fin).duration
    vs=E+0.12 if i>0 else 0.3
    beats.append(dict(b,E=round(E,3),vs=round(vs,3),dur=round(d,3),idx=i,pages=pages))
    E=vs+d+0.2
total=round(E+2.0,2)   # last line holds ~1.6s+

# ---- audio: music, whoosh x2 variants, pop ----
sr=44100; n=int(sr*total); tt=np.arange(n)/sr; beat=60/104
pad=sum(np.sin(2*np.pi*f*tt)*a for f,a in [(110,.5),(164.8,.35),(220,.3),(277.2,.2),(329.6,.15)])*(0.6+0.4*np.sin(2*np.pi*0.125*tt))
bass=np.zeros(n); hats=np.zeros(n); rng=np.random.default_rng(7)
for j in range(int(total/beat)+1):
    s0=int(j*beat*sr); L=min(int(0.32*sr),n-s0)
    if L>0: bass[s0:s0+L]+=np.sin(2*np.pi*(55 if j%4<2 else 65.4)*np.arange(L)/sr)*np.exp(-np.arange(L)/(0.09*sr))*0.9
    s1=int((j+0.5)*beat*sr); L=min(int(0.05*sr),n-s1)
    if L>0: hats[s1:s1+L]+=rng.standard_normal(L)*np.exp(-np.arange(L)/(0.012*sr))*0.12
m=(0.5*pad/np.abs(pad).max()+0.55*bass+hats)*np.minimum(1,tt/0.8)*np.minimum(1,(total-tt)/1.2)
m=0.5*m/np.abs(m).max(); sf.write(OUT+"/assets/music.wav",np.stack([m,m],1),sr)
for v,(f,w) in enumerate([(1400,1800),(900,1400)]):
    subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"anoisesrc=d=0.5:c=pink:s={v+3}:r=44100","-af",
      f"bandpass=f={f}:width_type=h:w={w},afade=t=in:d=0.28,afade=t=out:st=0.28:d=0.22,volume=2.4",OUT+f"/assets/whoosh{v}.wav"],check=True)
tp=np.arange(int(0.18*sr))/sr; pop=np.sin(2*np.pi*(520-1400*tp)*tp)*np.exp(-tp/0.04)
sf.write(OUT+"/assets/pop.wav",0.8*pop,sr)

# ---- html ----
def caption(b):
    i=b["idx"]; html=""; js=""
    for p,pg in enumerate(b["pages"]):
        words=pg["text"].split()
        lens=np.array([len(re.sub(r"[^A-Za-z]","",w))+1.5 for w in words],float); cum=np.concatenate([[0],np.cumsum(lens)])/lens.sum()
        pst=round(b["vs"]+pg["start"],3)
        pend=round(b["vs"]+(b["pages"][p+1]["start"] if p+1<len(b["pages"]) else b["dur"]),3)
        anchor=int(np.argmax(lens)); ws=""
        html+=f'<div class="pg" id="pg{i}_{p}">'
        for j,w in enumerate(words):
            wt=round(pst+cum[j]*pg["dur"]-0.04,3)
            html+=f'<span class="w" id="w{i}_{p}_{j}">{w}</span> '
            y,du,ea=(60,0.18,"expo.out") if j==anchor else (40,0.14,"power4.out")
            js+=f'tl.set("#w{i}_{p}_{j}",{{opacity:1,color:"#4DD0E1"}},{wt});tl.fromTo("#w{i}_{p}_{j}",{{y:{y}}},{{y:0,duration:{du},ease:"{ea}"}},{wt});\n'
            if j+1<len(words): js+=f'tl.set("#w{i}_{p}_{j}",{{color:"#E8EDF2"}},{round(pst+cum[j+1]*pg["dur"]-0.04,3)});\n'
            else: js+=f'tl.set("#w{i}_{p}_{j}",{{color:"#E8EDF2"}},{round(pst+pg["dur"],3)});\n'
        html+='</div>'
        js+=f'tl.set("#pg{i}_{p}",{{opacity:1}},{round(pst-0.05,3)});tl.set("#pg{i}_{p}",{{opacity:0}},{pend});\n'
    return html,js
scenes="";js="";sfx=""
for b in beats:
    i=b["idx"]; E_=b["E"]; nxt=beats[i+1]["E"] if i+1<len(beats) else None
    end=(nxt+0.2) if nxt is not None else total
    ch,cj=caption(b)
    scenes+=f'''<div class="scene clip" id="s{i}" data-start="{E_}" data-duration="{round(end-E_,3)}" data-track-index="{10+i}"><div class="stage" id="st{i}"><div class="fit">{b["visual"]}</div></div><div class="cap">{ch}</div></div>
<audio src="assets/vo{i}.wav" data-start="{b["vs"]}" data-duration="{b["dur"]}" data-track-index="{40+i}"></audio>\n'''
    if i>0:
        js+=f'tl.fromTo("#s{i}",{{x:{W},opacity:0.35}},{{x:0,opacity:1,duration:0.3,ease:"power4.out"}},{E_});\n'
        sfx+=f'<audio src="assets/whoosh{i%2}.wav" data-start="{round(max(0,E_-0.16),3)}" data-duration="0.5" data-track-index="50" data-volume="0.55"></audio>\n'
    if nxt is not None:
        js+=f'tl.to("#s{i}",{{x:-{W},opacity:0,duration:0.3,ease:"power4.in"}},{round(nxt-0.0,3)-0.0});\n'.replace(f'{round(nxt,3)}-0.0',str(round(nxt,3)))
    js+=f'tl.fromTo("#st{i}",{{scale:1}},{{scale:1.06,duration:{round(end-E_,3)},ease:"none",transformOrigin:"50% 40%"}},{E_});\n'
    for so in b.get('sfx',[]): sfx+=f'<audio src="assets/pop.wav" data-start="{round(E_+0.3+so,3)}" data-duration="0.2" data-track-index="50" data-volume="0.45"></audio>\n'
    js+=cj+b.get("js","").replace("@T",str(round(E_+0.3,3)))+"\n"

# exits: scene i exits symmetric around next seam: start at nxt-0.15 .. +0.15 is mirrored with entry starting nxt
js=js.replace("","")
particles=''.join(f'<div class="dot clip" id="pt{k}" data-start="0" data-duration="{total}" data-track-index="{2+k}" style="left:{(k*173)%1080}px;top:{(k*311)%1500+60}px;width:{6+k%3*3}px;height:{6+k%3*3}px;opacity:{0.25+0.1*(k%4)}"></div>' for k in range(14))
ptjs=''.join(f'tl.to("#pt{k}",{{x:-{200+k*40},duration:{total},ease:"none"}},0);' for k in range(14))
html=f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="node_modules/gsap/dist/gsap.min.js"></script>
<style>
:root{{--bg:#0A0E14;--cyan:#4DD0E1;--purple:#7C4DFF;--ink:#E8EDF2}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#0A0E14}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Inter,Helvetica,Arial,sans-serif;color:var(--ink);background:#0A0E14}}
#bg{{position:absolute;inset:0;background:radial-gradient(900px 900px at 80% 15%,rgba(124,77,255,.35),transparent 60%),radial-gradient(900px 900px at 10% 85%,rgba(77,208,225,.28),transparent 60%),linear-gradient(180deg,#0A0E14,#131B26)}}
#grid{{position:absolute;inset:-180px;background-image:linear-gradient(rgba(77,208,225,.10) 2px,transparent 2px),linear-gradient(90deg,rgba(77,208,225,.10) 2px,transparent 2px);background-size:90px 90px}}
.scene{{position:absolute;inset:0}}.stage{{position:absolute;inset:0}}.fit{{position:absolute;inset:0;transform:scale(.88);transform-origin:540px 250px}}.dot{{position:absolute;border-radius:50%;background:#4DD0E1}}
.cap{{position:absolute;left:70px;right:150px;top:1235px;font-size:72px;font-weight:800;line-height:1.1;letter-spacing:-1px;text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.pg{{position:absolute;left:0;right:0;opacity:0}}.w{{display:inline-block;opacity:0}}
.big{{position:absolute;left:0;right:0;text-align:center;font-weight:900;letter-spacing:-4px}}
.tag{{position:absolute;left:90px;top:290px;font-size:34px;letter-spacing:8px;color:var(--cyan);font-weight:700}}
#prog{{position:absolute;left:0;bottom:0;height:12px;width:1080px;background:linear-gradient(90deg,var(--cyan),var(--purple));transform-origin:left}}
.btn{{position:absolute;left:140px;right:140px;top:1040px;height:130px;border-radius:70px;background:linear-gradient(90deg,var(--cyan),#B39DFF);display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:800;color:#0A0E14}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"></div>
<div id="grid" class="clip" data-start="0" data-duration="{total}" data-track-index="1"></div>
{particles}
{scenes}
<div id="prog" class="clip" data-start="0" data-duration="{total}" data-track-index="30"></div>
<audio src="assets/music.wav" data-start="0" data-duration="{total}" data-track-index="60" data-volume="0.22"></audio>
{sfx}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
tl.to("#grid",{{x:-180,duration:{total},ease:"none"}},0);{ptjs}
tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{total},ease:"none"}},0);
{js}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>'''
_c=[0]
def _id(m):
    _c[0]+=1; return f'<audio id="au{_c[0]}" '
html=re.sub(r'<audio ',_id,html)
open(OUT+"/index.html","w").write(html); print("TOTAL",total,[ (b["E"],b["vs"]) for b in beats])
