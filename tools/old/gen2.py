import json, subprocess, sys, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

SPEC=json.load(open(sys.argv[1])); OUT=sys.argv[2]
os.makedirs(OUT+"/assets",exist_ok=True); os.makedirs(OUT+"/node_modules/gsap/dist",exist_ok=True)
subprocess.run(["cp","/home/claude/hf/demo/node_modules/gsap/dist/gsap.min.js",OUT+"/node_modules/gsap/dist/"],check=True)
for f in ("hyperframes.json","meta.json","package.json"):
    subprocess.run(["cp","/home/claude/hf/demo/"+f,OUT+"/"+f])
VOICE=SPEC.get("voice","af_bella"); SPEED=SPEC.get("speed",1.12)
k=Kokoro("/home/claude/tts/kokoro.onnx","/home/claude/tts/voices.bin")
W=130  # seam travel px (~12% of 1080)
def energize(a,b):
    subprocess.run(["ffmpeg","-v","error","-y","-i",a,"-af","asetrate=24000*1.04,aresample=24000,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,equalizer=f=3200:t=q:w=1:g=3,volume=1.6",b],check=True)

E=0.0; beats=[]
for i,b in enumerate(SPEC["beats"]):
    s,sr=k.create(b["voice"],voice=VOICE,speed=SPEED,lang="en-us")
    raw=f"{OUT}/assets/raw{i}.wav"; fin=f"{OUT}/assets/vo{i}.wav"
    sf.write(raw,s,sr); energize(raw,fin)
    d=sf.info(fin).duration
    vs=E+0.12 if i>0 else 0.3
    beats.append(dict(b,E=round(E,3),vs=round(vs,3),dur=round(d,3),idx=i))
    E=vs+d+0.2
total=round(E+1.6,2)   # last line holds ~1.6s+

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
    words=b["caption"].split(); i=b["idx"]
    lens=np.array([len(w.strip('.,!?')) +1 for w in words],float); cum=np.concatenate([[0],np.cumsum(lens)])/lens.sum()
    anchor=int(np.argmax(lens)); html=""; js=""
    for j,w in enumerate(words):
        wt=round(b["vs"]+cum[j]*b["dur"]*0.88,3)
        cls="w a" if j==anchor else "w"
        html+=f'<span class="{cls}" id="w{i}_{j}">{w}</span> '
        y,du,ea=(70,0.2,"expo.out") if j==anchor else (46,0.15,"power4.out")
        js+=f'tl.set("#w{i}_{j}",{{opacity:1}},{wt});tl.fromTo("#w{i}_{j}",{{y:{y}}},{{y:0,duration:{du},ease:"{ea}"}},{wt});\n'
    return html,js
scenes="";js="";sfx=""
for b in beats:
    i=b["idx"]; E_=b["E"]; nxt=beats[i+1]["E"] if i+1<len(beats) else None
    end=(nxt+0.2) if nxt is not None else total
    ch,cj=caption(b)
    scenes+=f'''<div class="scene clip" id="s{i}" data-start="{E_}" data-duration="{round(end-E_,3)}" data-track-index="{10+i}">{b["visual"]}<div class="cap">{ch}</div></div>
<audio src="assets/vo{i}.wav" data-start="{b["vs"]}" data-duration="{b["dur"]}" data-track-index="{40+i}"></audio>\n'''
    if i>0:
        js+=f'tl.fromTo("#s{i}",{{x:{W},opacity:0.35}},{{x:0,opacity:1,duration:0.3,ease:"power4.out"}},{E_});\n'
        sfx+=f'<audio src="assets/whoosh{i%2}.wav" data-start="{round(max(0,E_-0.16),3)}" data-duration="0.5" data-track-index="50" data-volume="0.55"></audio>\n'
    if nxt is not None:
        js+=f'tl.to("#s{i}",{{x:-{W},opacity:0,duration:0.3,ease:"power4.in"}},{round(nxt-0.0,3)-0.0});\n'.replace(f'{round(nxt,3)}-0.0',str(round(nxt,3)))
    js+=cj+b.get("js","").replace("@T",str(round(E_+0.3,3)))+"\n"
sfx+=f'<audio src="assets/pop.wav" data-start="0.34" data-duration="0.2" data-track-index="50" data-volume="0.5"></audio>\n'
# exits: scene i exits symmetric around next seam: start at nxt-0.15 .. +0.15 is mirrored with entry starting nxt
js=js.replace("","")
html=f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="node_modules/gsap/dist/gsap.min.js"></script>
<style>
:root{{--bg:#0A0E14;--cyan:#4DD0E1;--purple:#7C4DFF;--ink:#E8EDF2}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#0A0E14}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Inter,Helvetica,Arial,sans-serif;color:var(--ink);background:#0A0E14}}
#bg{{position:absolute;inset:0;background:radial-gradient(900px 900px at 80% 15%,rgba(124,77,255,.35),transparent 60%),radial-gradient(900px 900px at 10% 85%,rgba(77,208,225,.28),transparent 60%),linear-gradient(180deg,#0A0E14,#131B26)}}
#grid{{position:absolute;inset:-180px;background-image:linear-gradient(rgba(77,208,225,.10) 2px,transparent 2px),linear-gradient(90deg,rgba(77,208,225,.10) 2px,transparent 2px);background-size:90px 90px}}
.scene{{position:absolute;inset:0}}
.cap{{position:absolute;left:70px;right:150px;top:1330px;font-size:80px;font-weight:800;line-height:1.08;letter-spacing:-1px;text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.w{{display:inline-block;opacity:0}} .w.a{{color:var(--cyan)}}
.big{{position:absolute;left:0;right:0;text-align:center;font-weight:900;letter-spacing:-4px}}
.tag{{position:absolute;left:70px;top:250px;font-size:34px;letter-spacing:8px;color:var(--cyan);font-weight:700}}
#prog{{position:absolute;left:0;bottom:0;height:12px;width:1080px;background:linear-gradient(90deg,var(--cyan),var(--purple));transform-origin:left}}
.btn{{position:absolute;left:140px;right:140px;top:1180px;height:130px;border-radius:70px;background:linear-gradient(90deg,var(--cyan),var(--purple));display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:800;color:#0A0E14}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"></div>
<div id="grid" class="clip" data-start="0" data-duration="{total}" data-track-index="1"></div>
{scenes}
<div id="prog" class="clip" data-start="0" data-duration="{total}" data-track-index="30"></div>
<audio src="assets/music.wav" data-start="0" data-duration="{total}" data-track-index="60" data-volume="0.22"></audio>
{sfx}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
tl.to("#grid",{{x:-180,duration:{total},ease:"none"}},0);
tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{total},ease:"none"}},0);
{js}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>'''
open(OUT+"/index.html","w").write(html); print("TOTAL",total,[ (b["E"],b["vs"]) for b in beats])
