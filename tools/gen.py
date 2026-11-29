import json, subprocess, sys, os, math
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

SPEC = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT+"/assets", exist_ok=True)
if not os.path.exists(OUT+"/node_modules"):
    os.makedirs(OUT+"/node_modules/gsap/dist"); subprocess.run(["cp","/home/claude/hf/demo/node_modules/gsap/dist/gsap.min.js",OUT+"/node_modules/gsap/dist/"])
for f in ("hyperframes.json","meta.json","package.json"):
    subprocess.run(["cp","/home/claude/hf/demo/"+f, OUT+"/"+f])

VOICE = SPEC.get("voice","af_bella"); SPEED = SPEC.get("speed",1.12)
k = Kokoro("/home/claude/tts/kokoro.onnx","/home/claude/tts/voices.bin")

def energize(path_in, path_out):
    subprocess.run(["ffmpeg","-v","error","-y","-i",path_in,"-af",
      "asetrate=24000*1.04,aresample=24000,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,equalizer=f=3200:t=q:w=1:g=3,volume=1.6",
      path_out], check=True)

t = 0.25; beats = []
for i,b in enumerate(SPEC["beats"]):
    s, sr = k.create(b["voice"], voice=VOICE, speed=SPEED, lang="en-us")
    raw = f"{OUT}/assets/raw{i}.wav"; fin = f"{OUT}/assets/vo{i}.wav"
    sf.write(raw, s, sr); energize(raw, fin)
    d = sf.info(fin).duration
    beats.append(dict(b, start=round(t,2), dur=round(d,2), idx=i))
    t += d + SPEC.get("gap",0.18)
total = round(t + 0.5, 2)

# music bed: pad + bass pulse + hats, 104 bpm
sr=44100; n=int(sr*total); tt=np.arange(n)/sr; bpm=104; beat=60/bpm
pad=sum(np.sin(2*np.pi*f*tt)*a for f,a in [(110,.5),(164.8,.35),(220,.3),(277.2,.2),(329.6,.15)])
pad*= (0.6+0.4*np.sin(2*np.pi*0.125*tt))
bass=np.zeros(n); hats=np.zeros(n)
rng=np.random.default_rng(7)
for j in range(int(total/beat)+1):
    s0=int(j*beat*sr)
    L=min(int(0.32*sr),n-s0)
    if L>0:
        env=np.exp(-np.arange(L)/(0.09*sr)); bass[s0:s0+L]+=np.sin(2*np.pi*(55 if j%4<2 else 65.4)*np.arange(L)/sr)*env*0.9
    s1=int((j+0.5)*beat*sr); L=min(int(0.05*sr),n-s1)
    if L>0: hats[s1:s1+L]+=rng.standard_normal(L)*np.exp(-np.arange(L)/(0.012*sr))*0.12
m=0.5*pad/np.abs(pad).max()+0.55*bass+hats
env=np.minimum(1,tt/0.8)*np.minimum(1,(total-tt)/1.2)
m=m*env; m=0.5*m/np.abs(m).max()
sf.write(OUT+"/assets/music.wav", np.stack([m,m],1), sr)

# ---------- HTML ----------
def words_html(text, bid):
    return "".join(f'<span class="w w{bid}">{w}</span> ' for w in text.split())

scenes=""; js=""
for b in beats:
    i=b["idx"]; st=b["start"]; du=b["dur"]
    # scene visibility window: extend to next beat start for continuity
    end = beats[i+1]["start"] if i+1<len(beats) else total
    sd = round(end-st+0.0,2)
    scenes += f'''<div class="scene clip" id="s{i}" data-start="{st}" data-duration="{sd}" data-track-index="{10+i}">
      {b["visual"]}
      <div class="cap" id="cap{i}">{words_html(b["caption"], i)}</div>
    </div>
    <audio src="assets/vo{i}.wav" data-start="{st}" data-duration="{du}" data-track-index="{40+i}"></audio>\n'''
    nwords=len(b["caption"].split())
    js += f'''
    tl.fromTo("#s{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{st});
    tl.fromTo(".w{i}",{{opacity:0,y:36,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.22,ease:"back.out(2)",stagger:{round(max(0.05,(du*0.85)/max(nwords,1)),3)}}},{st+0.05});
    {b.get("js","").replace("@T", str(st))}
    '''

html=f'''<!doctype html><html lang="en" data-resolution="portrait"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="node_modules/gsap/dist/gsap.min.js"></script>
<style>
:root{{--bg:#0A0E14;--bg2:#131B26;--cyan:#4DD0E1;--purple:#7C4DFF;--ink:#E8EDF2;--grey:#6B7C8F}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:var(--bg)}}
#root{{position:relative;width:1080px;height:1920px;font-family:Inter,Helvetica,Arial,sans-serif;color:var(--ink);overflow:hidden;
 background:radial-gradient(900px 900px at 80% 15%,rgba(124,77,255,.35),transparent 60%),radial-gradient(900px 900px at 10% 85%,rgba(77,208,225,.28),transparent 60%),linear-gradient(180deg,#0A0E14,#131B26)}}
#grid{{position:absolute;inset:-100px;background-image:linear-gradient(rgba(77,208,225,.10) 2px,transparent 2px),linear-gradient(90deg,rgba(77,208,225,.10) 2px,transparent 2px);background-size:90px 90px}}
.orb{{position:absolute;border-radius:50%;filter:blur(2px)}}
.scene{{position:absolute;inset:0}}
.cap{{position:absolute;left:70px;right:150px;top:1330px;font-size:78px;font-weight:800;line-height:1.08;letter-spacing:-1px;text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.cap .w{{display:inline-block}}
.big{{position:absolute;left:0;right:0;text-align:center;font-weight:900;letter-spacing:-4px}}
.tag{{position:absolute;left:70px;top:250px;font-size:34px;letter-spacing:8px;color:var(--cyan);font-weight:700}}
#prog{{position:absolute;left:0;bottom:0;height:12px;width:1080px;background:linear-gradient(90deg,var(--cyan),var(--purple));transform-origin:left}}
.btn{{position:absolute;left:140px;right:140px;top:1180px;height:130px;border-radius:70px;background:linear-gradient(90deg,var(--cyan),var(--purple));display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:800;color:#0A0E14}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
 <div id="grid" class="clip" data-start="0" data-duration="{total}" data-track-index="0"></div>
 {''.join(f'<div class="orb clip" id="o{j}" data-start="0" data-duration="{total}" data-track-index="{1+j}" style="width:{w}px;height:{w}px;left:{x}px;top:{y}px;background:{c}"></div>' for j,(w,x,y,c) in enumerate([(220,100,300,"rgba(77,208,225,.18)"),(300,700,700,"rgba(124,77,255,.20)"),(160,820,200,"rgba(77,208,225,.14)"),(260,-60,1100,"rgba(124,77,255,.16)")]))}
 {scenes}
 <div id="prog" class="clip" data-start="0" data-duration="{total}" data-track-index="30"></div>
 <audio src="assets/music.wav" data-start="0" data-duration="{total}" data-track-index="60" data-volume="0.22"></audio>
</div>
<script>
const tl=gsap.timeline({{paused:true}});
tl.to("#grid",{{y:90,duration:{total},ease:"none"}},0);
tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{total},ease:"none"}},0);
[["#o0",40,-60],["#o1",-50,70],["#o2",30,90],["#o3",60,-40]].forEach(([id,dx,dy],j)=>tl.to(id,{{x:dx,y:dy,duration:{total},ease:"sine.inOut"}},0));
{js}
window.__timelines=window.__timelines||{{}}; window.__timelines["main"]=tl; tl.seek(0);
</script></body></html>'''
open(OUT+"/index.html","w").write(html)
print("TOTAL",total)
