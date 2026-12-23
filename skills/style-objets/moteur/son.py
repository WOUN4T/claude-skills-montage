# python son.py voix.mp3 duree : voix + bruitages doux -> son.wav (adapter les temps put(...))
import sys,subprocess,numpy as np; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p26_audio as A
from scipy.io import wavfile
SR=44100; VOIX=sys.argv[1] if len(sys.argv)>1 else "voix.mp3"; D=float(sys.argv[2]) if len(sys.argv)>2 else 14.9; n=int(D*SR); V=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",VOIX,"-t",str(D),"-af",f"afade=t=out:st={D-.06}:d=0.06","-ac","1","-ar","44100","-f","f32le","-"],capture_output=True).stdout,"f4").astype(float); V=np.pad(V,(0,max(0,n-len(V))))[:n]; V/=np.abs(V).max()
b=A.sfx_bank(); r=np.random.default_rng(2); X=np.zeros(n+SR)
def put(s,t,g): i=int(t*SR); X[i:i+len(s)]+=s[:len(X)-i]*g
def paper(d): m=int(d*SR); return A.bandpass(r.normal(0,1,m),900,5200)*np.sin(np.pi*np.arange(m)/m)**1.5*(.6+.4*A.lowpass(r.normal(0,1,m),30)/.03).clip(.2,1.4)
def clink(): m=int(.3*SR); t=np.arange(m)/SR; return sum(np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,q in((2100,32),(3370,45),(4920,60)))*.25+A.highpass(r.normal(0,1,m),2500)*np.exp(-t*160)*.5
def tick(): m=int(.03*SR); return A.bandpass(r.normal(0,1,m),1500,6000)*np.exp(-np.arange(m)/SR*180)
def soft(s,d): return A.lowpass(s,d)
for t,g in((12.93,.26),(5.1,.12)): put(b["stamp"],t,g)
for t in(1.22,7.16): put(b["pop"],t,.10)
for k in range(15): put(tick(),4.22+.6*(k/15)**.75,.16)
put(clink(),4.86,.16)
for t0,n0 in((2.38,16),(7.8,16)):
    for k in range(n0): put(A.lowpass(tick(),2600),t0+k*.032+r.random()*.015,.30)
for t,d in((5.06,.3),(12.34,.24),(4.95,.2)): put(paper(d),t,.12)
for i in range(4): put(tick(),9.12+i*.09,.18); put(paper(.1),10.03+i*.1,.10)
put(tick(),3.64,.18)
for k in range(8): put(tick(),13.2+k/18,.12)
X*=1
wavfile.write("son.wav",SR,(np.clip((V+X[:n])*.6,-1,1)*32767).astype("i2"))
