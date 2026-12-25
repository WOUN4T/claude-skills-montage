# voix + petits bruitages doux (apparition des vignettes et des titres). Pas de musique ; swoosh rares et légers.
import numpy as np,subprocess
from scipy.io import wavfile
import plan
S=plan.S;BRUITS=getattr(plan,'BRUITS',[])
subprocess.run("ffmpeg -v error -y -i voix.mp3 -ac 1 -ar 48000 -c:a pcm_s16le voix.wav",shell=True,check=True)
SR,V=wavfile.read("voix.wav");V=V.astype(float);V/=np.abs(V).max();X=np.zeros(len(V)+SR*2)
T=lambda d:np.arange(int(d*SR))/SR
def pop(f=520): x=T(.09);return np.sin(6.283*(f*x+f*.35*(1-np.exp(-x*60))/60*8))*np.exp(-x*48)*np.minimum(1,x/.002)
def boum(): x=T(.55);return np.sin(6.283*(52*x+2.4*(1-np.exp(-x*22))))*np.exp(-x*8)
def tic(): x=T(.05);return np.sin(6.283*1500*x)*np.exp(-x*110)
def put(s,t,g): i=int(t*SR);X[i:i+len(s)]+=s*g
R=np.random.default_rng(3)
def lp(x,k): return np.convolve(x,np.ones(k)/k,"same")
def papier(): x=T(.16);return lp(R.normal(size=len(x)),5)*np.exp(-((x-.05)/.035)**2)
def ding(f=1318): x=T(.9);return (np.sin(6.283*f*x)+.4*np.sin(6.283*f*2.01*x))*np.exp(-x*6)*np.minimum(1,x/.003)
def photo(): x=T(.12);n=lp(R.normal(size=len(x)),3);return n*(np.exp(-x*160)+.8*np.where(x>.055,np.exp(-(x-.055)*160),0))
def coeur(): a=boum();y=np.zeros(int(.85*SR));y[:len(a)]+=a;k=int(.26*SR);y[k:k+len(a)]+=a*.7;return y
def grave(d=1.5): x=T(d);return lp(lp(R.normal(size=len(x)),160),160)*9*np.exp(-x*2.6)*np.minimum(1,x/.01)+np.sin(6.283*42*x)*np.exp(-x*3)
def monte(d,a,b): x=T(d);f=a+(b-a)*x/d;return np.sin(6.283*np.cumsum(f)/SR)*np.sin(np.pi*x/d)**.6
def faux(): x=T(.35);return (np.sin(6.283*196*x)+.5*np.sin(6.283*207*x))*np.exp(-x*9)*np.minimum(1,x/.004)
JAUNE="#ffcf3f";ev=[]
def E(nom,s,t,g): ev.append((round(t,2),nom));put(s,t,g)
for s in S:
    if s["k"]=="title": E("boum",boum(),s["t"]+.1,.20);E("ding",ding(880),s["t"]+.14,.035)
    elif s["k"] in("board","bars"):
        for j,c in enumerate(s["cards"]):
            E("pop",pop(470+60*(j%4)),c["t"],.13)
            if c["dim"]: E("faux",faux(),c["dim"],.06)
        for h in s.get("pills",[]): E("papier",papier(),h[1],.30);E("pop",pop(560),h[1]+.05,.07)
        for l in s.get("links",[]): E("tic",tic(),l[2],.06);E("tic",tic(),l[2]+.28,.05)
        for g in s.get("tags",[]): E("ding",ding(660),g[2],.08)
        if s["k"]=="bars":
            for v0,v1,a,b in s["v"]: E("jauge",monte(b-a,*((220,520) if v1>v0 else (480,170))),a,.05)
    elif s.get("big"): E("boum",boum(),s["tl"],.20)
    elif s["label"]:   # on varie : 2 hauteurs de pop, papier, tic
        nl=globals().get("nl",-1)+1;x=nl%4;E(*(("pop",pop(420),s["tl"],.11),("papier",papier(),s["tl"]-.03,.24),("pop",pop(610),s["tl"],.09),("tic",tic(),s["tl"],.2))[x])
# scènes Ryuga : impact sur les titres de feu, pop sur les plaques et les barres
for s in S:
    for e in s["ry"][2] if s.get("ry") else ():
        if e[0]=="f": E("boum",boum(),e[2],.20)
        else: E("pop",pop(440),e[2],.10)
def souffle(d=.42): x=T(d);n=R.normal(size=len(x));e=np.sin(np.pi*(x/d)**.7)**2;return (lp(n,9)-lp(n,60))*e
# swoosh légers : un tableau sur deux et les titres de suspects, jamais sur les coupes d'extraits
bd=[s for s in S if s["k"] in("board","bars")]
for i,s in enumerate(bd):
    if i%2==0: E("swoosh",souffle(),s["t"]-.16,.17)
for s in S:
    if s["k"]=="title" and "SUSPECT" in s["txt"]: E("swoosh",souffle(.5),s["t"]-.2,.17)
# bruitages posés sur le sens : BRUITS=[(nom, instant, volume)] dans plan.py
SONS=dict(photo=photo,grave=grave,coeur=coeur,ding=ding,boum=boum,pop=pop,papier=papier,tic=tic,faux=faux,swoosh=souffle)
for n,t,g in BRUITS: E(n,SONS[n](),t,g)
from collections import Counter;print(Counter(n for _,n in ev))
print(len(ev),"bruitages")
F=X[:len(V)]*(0 if getattr(plan,"SANS_BRUITAGES",False) else 1);dB=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
act=np.abs(V)>.02;print("voix",round(dB(V[act]),1),"dB / bruitages pic",round(20*np.log10(np.abs(F).max()),1),"dB")
wavfile.write("son.wav",SR,(np.clip((V+F)*.6,-1,1)*32767).astype("i2"))
