import json, math, sys
beats=[]
# ---------- S0: arch build ----------
def sector(cx,cy,r1,r2,a1,a2):
    p=lambda r,a:(cx+r*math.cos(math.radians(a)), cy-r*math.sin(math.radians(a)))
    x1,y1=p(r2,a1);x2,y2=p(r2,a2);x3,y3=p(r1,a2);x4,y4=p(r1,a1)
    return f"M{x1:.1f} {y1:.1f} A{r2} {r2} 0 0 0 {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} A{r1} {r1} 0 0 1 {x4:.1f} {y4:.1f} Z"
cx,cy=540,1010
N=9; wedges=""
for k in range(N):
    a1=180-k*(180/N)-1.2; a2=180-(k+1)*(180/N)+1.2
    wedges+=f"<path class='st0' d='{sector(cx,cy,150,265,a1,a2)}' fill='#1C2733' stroke='#4DD0E1' stroke-width='4'/>"
pillars="".join(f"<rect class='pl0' x='{x}' y='{cy}' width='115' height='{y}' fill='#1C2733' stroke='#4DD0E1' stroke-width='4'/>" for x,y in [(275,240),(690,240)])
v0=f"""<div class='tag'>DEEP AI INSIDER</div>
<svg width='1080' height='1920' viewBox='0 0 1080 1920'>
<g id='rings0' fill='none' stroke='#4DD0E1' stroke-width='5'><circle cx='540' cy='430' r='110'/><circle cx='540' cy='430' r='110'/><circle cx='540' cy='430' r='110'/></g>
</svg>
<div class='big' id='n0' style='top:310px;font-size:250px;color:#4DD0E1'>2,000</div>
<div class='big' id='y0' style='top:590px;font-size:100px'>YEARS OLD</div>
<svg width='1080' height='1920' viewBox='0 0 1080 1920'><g id='arch0'>{pillars}{wedges}</g>
<path id='cr0' d='M540 745 L520 810 L556 860 L528 930 L548 1010' fill='none' stroke='#E8EDF2' stroke-width='9' stroke-linecap='round' stroke-linejoin='round' opacity='0'/></svg>"""
js0="""
tl.fromTo('#rings0 circle',{scale:0.4,opacity:0.9,transformOrigin:'540px 430px'},{scale:4.2,opacity:0,duration:1.4,ease:'power2.out',stagger:0.28},0.2);
tl.fromTo('#y0',{y:50,opacity:0},{y:0,opacity:1,duration:0.18,ease:'expo.out'},0.3);
tl.fromTo('#arch0 .pl0',{opacity:0,y:60},{opacity:1,y:0,duration:0.3,ease:'expo.out',stagger:0.08},0.5);
tl.fromTo('#arch0 .st0',{opacity:0,y:-90,scale:0.85,transformOrigin:'540px 1010px'},{opacity:1,y:0,scale:1,duration:0.28,ease:'power4.out',stagger:{each:0.07,from:'edges'}},0.7);
tl.set('#cr0',{opacity:1},1.9); tl.fromTo('#cr0',{strokeDasharray:400,strokeDashoffset:400},{strokeDashoffset:0,duration:0.5,ease:'power3.in'},1.9);
"""
beats.append(dict(voice="Wait, what?! Two thousand year old concrete that heals its own cracks?!",visual=v0,js=js0,sfx=[0.7]))
# ---------- S1: exploded isometric stack ----------
def plate(id,cy,top,side,label,extra=""):
    return f"""<g transform='translate(420 {cy})'><g id='{id}'>
<polygon points='-260,0 0,130 0,165 -260,35' fill='{side}'/><polygon points='260,0 0,130 0,165 260,35' fill='{side}' opacity='0.75'/>
<polygon points='0,-130 260,0 0,130 -260,0' fill='{top}' stroke='#4DD0E1' stroke-width='3'/>{extra}</g></g>"""
clasts="".join(f"<ellipse class='cl1' cx='{x}' cy='{y}' rx='22' ry='11' fill='#E8EDF2'/>" for x,y in [(-120,0),(-30,40),(60,-30),(120,25),(10,-5),(-60,-45)])
labels=[("SEAWATER PASTE",470,"#7C4DFF"),("LIME CLASTS",690,"#E8EDF2"),("VOLCANIC ASH",910,"#4DD0E1"),("STONE AGGREGATE",1130,"#6B7C8F")]
lab="".join(f"<g transform='translate(710 {y})'><g class='lb1'><line x1='-40' y1='0' x2='-8' y2='0' stroke='{c}' stroke-width='3'/><text x='4' y='12' font-size='34' font-weight='800' fill='{c}' font-family='Inter,Helvetica,Arial,sans-serif'>{t}</text></g></g>" for t,y,c in labels)
v1=f"""<div class='tag'>INSIDE THE CONCRETE</div>
<svg width='1080' height='1920' viewBox='0 0 1080 1920'>
{plate('p1d',1130,'#1C2733','#10161e','')}
{plate('p1c',910,'#164a54','#0e2e35','')}
{plate('p1b',690,'#1C2733','#10161e','',clasts)}
{plate('p1a',470,'#3a2a7a','#241a4d','')}
{lab}</svg>"""
js1="""
['#p1d','#p1c','#p1b','#p1a'].forEach((id,i)=>{const fy=[1130,910,690,470][i];
 tl.fromTo(id,{y:-420+ (3-i)*0},{y:0,duration:0.001},@T-0.001);});
tl.fromTo('#p1d',{y:-350-350,opacity:0},{y:-350,opacity:1,duration:0.4,ease:'power4.out'},@T);
tl.fromTo('#p1c',{y:-350-560,opacity:0},{y:-350+ -0,opacity:1,duration:0.4,ease:'power4.out'},@T+0.05);
"""
# simpler explicit animation (override js1)
js1="""
tl.set(['#p1a','#p1b','#p1c','#p1d'],{opacity:0});
tl.set('#p1d',{y:-290}); tl.set('#p1c',{y:-110}); tl.set('#p1b',{y:70}); tl.set('#p1a',{y:250});
tl.set('#p1d',{opacity:1},@T); tl.fromTo('#p1d',{y:-700},{y:-290,duration:0.35,ease:'power4.out'},@T);
tl.set('#p1c',{opacity:1},@T+0.1); tl.fromTo('#p1c',{y:-760},{y:-110,duration:0.35,ease:'power4.out'},@T+0.1);
tl.set('#p1b',{opacity:1},@T+0.2); tl.fromTo('#p1b',{y:-820},{y:70,duration:0.35,ease:'power4.out'},@T+0.2);
tl.set('#p1a',{opacity:1},@T+0.3); tl.fromTo('#p1a',{y:-880},{y:250,duration:0.35,ease:'power4.out'},@T+0.3);
tl.to(['#p1a','#p1b','#p1c','#p1d'],{y:0,duration:0.7,ease:'power3.inOut'},@T+1.0);
tl.set('.lb1',{opacity:0}); tl.fromTo('.lb1',{x:60,opacity:0},{x:0,opacity:1,duration:0.3,ease:'power4.out',stagger:0.1},@T+1.4);
tl.to(['#p1a','#p1c','#p1d'],{opacity:0.3,duration:0.4,ease:'power2.inOut'},@T+2.6);
tl.fromTo('.cl1',{fill:'#E8EDF2'},{fill:'#4DD0E1',duration:0.4,stagger:0.06},@T+2.7);
"""
beats.append(dict(voice="The Romans mixed in tiny chunks of lime, hidden inside the concrete!",visual=v1,js=js1,sfx=[0.65,1.7]))
# ---------- S2: healing ----------
crack="M540 560 L505 680 L565 800 L520 920 L575 1060"
v2=f"""<div class='tag'>SELF-HEALING</div>
<svg width='1080' height='1920' viewBox='0 0 1080 1920'>
<circle cx='540' cy='370' r='110' fill='none' stroke='#1C2733' stroke-width='22'/>
<circle id='ring2' cx='540' cy='370' r='110' fill='none' stroke='#4DD0E1' stroke-width='22' stroke-linecap='round' transform='rotate(-90 540 370)' stroke-dasharray='691' stroke-dashoffset='691'/>
<text id='pct2' x='540' y='392' text-anchor='middle' font-size='64' font-weight='900' fill='#E8EDF2' font-family='Inter,Helvetica,Arial,sans-serif'>0%</text>
<rect x='120' y='560' width='840' height='560' rx='28' fill='#1C2733' stroke='#4DD0E1' stroke-width='5'/>
<g fill='#4DD0E1'><circle cx='250' cy='680' r='28'/><circle cx='780' cy='660' r='24'/><circle cx='330' cy='960' r='32'/><circle cx='760' cy='990' r='28'/><circle cx='540' cy='880' r='20'/></g>
<path d='{crack}' fill='none' stroke='#0A0E14' stroke-width='16' stroke-linecap='round' stroke-linejoin='round'/>
<path id='hl2g' d='{crack}' fill='none' stroke='#4DD0E1' stroke-width='34' stroke-linecap='round' stroke-linejoin='round' opacity='0.35' stroke-dasharray='900' stroke-dashoffset='900'/>
<path id='hl2' d='{crack}' fill='none' stroke='#4DD0E1' stroke-width='18' stroke-linecap='round' stroke-linejoin='round' stroke-dasharray='900' stroke-dashoffset='900'/>
<g id='dr2' fill='#7C4DFF'><circle cx='520' cy='470' r='13'/><circle cx='560' cy='440' r='10'/><circle cx='500' cy='430' r='9'/></g>
<g id='sp2' fill='#E8EDF2'>{''.join(f"<circle class='spk' cx='{x}' cy='{y}' r='7'/>" for x,y in [(505,680),(565,800),(520,920),(575,1060),(540,560)])}</g></svg>"""
js2="""
tl.fromTo('#dr2 circle',{y:0,opacity:1},{y:150,opacity:0,duration:0.7,ease:'power1.in',stagger:0.12},@T+0.2);
tl.to('#hl2g',{strokeDashoffset:0,duration:1.5,ease:'power2.inOut'},@T+0.9);
tl.to('#hl2',{strokeDashoffset:0,duration:1.5,ease:'power2.inOut'},@T+0.9);
tl.to('#ring2',{strokeDashoffset:0,duration:1.5,ease:'power2.inOut'},@T+0.9);
const o2={v:0}; tl.to(o2,{v:100,duration:1.5,ease:'power2.inOut',onUpdate:()=>{document.getElementById('pct2').textContent=Math.round(o2.v)+'%';}},@T+0.9);
tl.fromTo('.spk',{scale:0,opacity:1,transformOrigin:'50% 50%'},{scale:3,opacity:0,duration:0.5,ease:'expo.out',stagger:0.05},@T+2.3);
"""
beats.append(dict(voice="Then water seeps into a crack, the lime reacts, and the crack seals itself!",visual=v2,js=js2,sfx=[2.35]))
# ---------- S3: CTA ----------
v3="""<div class='tag'>DEEP AI INSIDER</div>
<svg width='1080' height='1920' viewBox='0 0 1080 1920'><g transform='translate(540 500)'><g id='env3'>
<rect x='-190' y='-120' width='380' height='250' rx='24' fill='#1C2733' stroke='#4DD0E1' stroke-width='6'/>
<polyline points='-190,-100 0,40 190,-100' fill='none' stroke='#4DD0E1' stroke-width='6' stroke-linejoin='round'/>
<circle id='dot3' cx='170' cy='-120' r='26' fill='#7C4DFF'/></g></g></svg>
<div class='big' id='c1' style='top:700px;font-size:110px'>FULL STORY</div>
<div class='big' id='c2' style='top:830px;font-size:110px;color:#4DD0E1'>+ SOURCES</div>
<div class='btn' id='cb'>READ IT FREE</div>"""
js3="""
tl.fromTo('#env3',{y:120,opacity:0,scale:0.8,transformOrigin:'50% 50%'},{y:0,opacity:1,scale:1,duration:0.4,ease:'expo.out'},@T);
tl.fromTo('#dot3',{scale:0,transformOrigin:'50% 50%'},{scale:1,duration:0.25,ease:'expo.out'},@T+0.5);
tl.fromTo('#c1',{x:-130,opacity:0},{x:0,opacity:1,duration:0.3,ease:'power4.out'},@T+0.15);
tl.fromTo('#c2',{x:-130,opacity:0},{x:0,opacity:1,duration:0.3,ease:'power4.out'},@T+0.28);
tl.fromTo('#cb',{y:60,opacity:0},{y:0,opacity:1,duration:0.3,ease:'expo.out'},@T+0.5);
"""
beats.append(dict(voice="Get the full story, with sources, in our free newsletter. Link in bio!",visual=v3,js=js3,sfx=[0.55]))
json.dump(dict(voice="am_michael",speed=1.08,beats=beats),open(sys.argv[1] if len(sys.argv)>1 else "spec.json","w"))
print("ok")
