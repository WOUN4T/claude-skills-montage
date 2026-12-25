# prep.py LARGEUR : extrait chaque plan en images, en évitant les coupes de l'épisode au début/à la fin
import sys,json,os,re,subprocess,zlib
from concurrent.futures import ThreadPoolExecutor as TP
import plan;from plan import S,DUR
from PIL import Image
WD=int(sys.argv[1]);OUT=f"v{WD}";os.makedirs(OUT,exist_ok=True)
sys.path.insert(0,".")
def crop(f): c=getattr(plan,"CROP",{}).get(os.path.basename(f)[:-4]);return f"crop={c}," if c else ""
def coupes(f,a,b):
    "coupes de l'épisode entre a et b, gardées en mémoire dans cuts.json"
    a=max(0,a);k=f"{f}|{a:.2f}|{b:.2f}"
    if k not in CC:
        r=subprocess.run(["ffmpeg","-hide_banner","-threads","1","-skip_frame","noref","-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",f,"-an","-vf",r"scale=192:-2,select=gt(scene\,0.18),showinfo","-f","null","-"],capture_output=True,text=True).stderr
        CC[k]=[a+float(x) for x in re.findall(r"pts_time:([0-9.]+)",r)]
    return CC[k]
CC=json.load(open("cuts.json")) if os.path.exists("cuts.json") else {}
J={};note=[]
def media(src,t0,d,w):
    if ":" not in src:   # i12 -> raw/0012.img, k12 -> raw3/0012.img, nom -> free/nom.jpg
        p=f"{OUT}/{src}.jpg";f=f"{'raw' if src[0]=='i' else 'raw3'}/{int(src[1:]):04d}.img" if re.fullmatch(r"[ik]\d+",src) else f"free/{src}.jpg"
        if not os.path.exists(p):
            m=Image.open(f).convert("RGB");k=min(1,WD*1.1/m.width);m.resize((int(m.width*k),int(m.height*k)),3).save(p,quality=92)
        return dict(p=p,n=1,t0=t0)
    e,s=src.split(":");s=float(s);M=.30;sp=1
    f=f"clips/{e}.mp4";cs=coupes(f,s-3,s+d+6);a=max([x for x in cs if x<=s+.5]+[0]);nx=[x for x in cs if x>s+.5];b=nx[0] if nx else 1e9
    if s<a+.05: s=a+.05
    if s+d>b-.05:
        s2=max(a+.05,b-.05-d)
        if s2+d<=b-.04: s=s2
        else:
            L=b-a-.1
            if L/d>=.6: s=a+.05;sp=L/d      # ralenti léger
            else:                            # plan trop court : on garde une coupe naturelle, loin des bords
                s=a+.05;inside=[x for x in cs if s<x<s+d];bad=[x for x in inside if s+d-x<.4]
                if bad: d2=bad[0]-s-.05;sp=d2/d
                note.append((round(t0,2),src,"plan",round(L,2),"besoin",round(d,2),"coupes",[round(x-s,2) for x in inside],"vit",round(sp,2)))
    key=f"{e}_{s:.2f}_{d:.2f}_{w}".replace(".","-");p=f"{OUT}/{key}";n=int(d*30)+2
    J[key]=(p,f,s,d,sp,w,n);return dict(p=p,n=n,t0=t0)
E=[];RYU=[]
def essai():
    "liste des (fichier, début, fin) à analyser, calculée à blanc pour tout lancer en parallèle"
    L=set();q=lambda v:round(v*30)/30
    for i,s in enumerate(S):
        t=q(s["t"]);e=min(q(S[i+1]["t"]),DUR) if i+1<len(S) else DUR
        R=[(s["src"],t,e)] if s["k"] in("full","title") and s["src"]!="ryuga" else []
        if s["k"] in("board","bars"):
            if s.get("bg"): R.append((s["bg"],t,e))
            R+=[(c["src"],c["t"],min([x["t"] for x in s["cards"] if x["slot"]==c["slot"] and x["t"]>c["t"]]+[e])) for c in s["cards"]]
        for src,a,b in R:
            if ":" in src: n,x=src.split(":");x=float(x);L.add((f"clips/{n}.mp4",x-3,x+(b-a)+6))
    return L
with TP(4) as x: list(x.map(lambda a:coupes(*a),essai()));json.dump(CC,open("cuts.json","w"))
for i,s in enumerate(S):
    s=dict(s);s["i"]=i;s["e"]=S[i+1]["t"] if i+1<len(S) else DUR;q=lambda v:round(v*30)/30;s["t"]=q(s["t"]);s["e"]=q(s["e"]) if i+1<len(S) else 9999
    e=min(s["e"],DUR)
    if s["k"]=="anim": s["e"]=e;s["m"]=dict(p="",n=1,t0=0)
    elif s["k"] in("board","bars"):
        if s.get("bg"): s["bgm"]=media(s["bg"],s["t"],e-s["t"],WD)
        if s["k"]=="bars": s.update(tt=s["t"]+.05,links=[],tags=[],slots=None)
        cs=[]
        for c in s["cards"]:
            nxt=min([x["t"] for x in s["cards"] if x["slot"]==c["slot"] and x["t"]>c["t"]]+[e]);cs.append(dict(c,m=media(c["src"],c["t"],nxt-c["t"],WD//2)))
        if s["k"]=="bars": cs=[dict(c,name=c["label"],label=None) for c in cs]
        s["cards"]=cs
    elif s["src"]=="ryuga":
        a,b=round(s["t"]*30),round(e*30);p=f"{OUT}/ryuga_{a}_{b}_{abs(zlib.crc32(repr(s['ry']).encode()))}";RYU.append((a,b,p,s["ry"]));s["m"]=dict(p=p,n=b-a,t0=s["t"]);s["ry"]=1
    else: s["m"]=media(s["src"],s["t"],e-s["t"],WD)
    E.append(s)
def run(j):
    p,f,s,d,sp,w,n=j
    if os.path.isdir(p) and len(os.listdir(p))>=n-3: return
    os.makedirs(p,exist_ok=True);subprocess.run(["ffmpeg","-v","error","-y","-threads","1","-ss",f"{s:.3f}","-i",f,"-frames:v",str(n),"-vf",f"setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,{crop(f)}scale={w}:-2","-q:v","3",p+"/%03d.jpg"],check=True,stdin=subprocess.DEVNULL)
with TP(4) as x: list(x.map(run,J.values()))
# scènes Ryuga : scenes.py est écrit ici, puis chaque scène est rendue seule par style_combat.py
if RYU:
    L=[]
    for a,b,p,(v,h,it,o) in RYU:
        L=[x for x in L if x[0]<a/30+.01];L+=[(round(a/30+.02,3),v,h,it,o),(round(b/30+.02,3),v,"",[])]
    open("scenes.py","w").write(f"DUR={DUR+1}\nFIX=[]\nSOUS_TITRES=False\nSC={L!r}\n")
    if not os.path.exists("words.json"): open("words.json","w").write("[]")
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1");env.pop("HD",None)
    if WD>1280: env["HD"]="1"
    def ryu(j):
        a,b,p,_=j
        if os.path.isdir(p) and len(os.listdir(p))>=b-a: return
        os.makedirs(p,exist_ok=True);subprocess.run([sys.executable,"style_combat.py",p+".mp4",str(a),str(b)],check=True,env=env)
        subprocess.run(["ffmpeg","-v","error","-y","-i",p+".mp4","-q:v","2",p+"/%03d.jpg"],check=True,stdin=subprocess.DEVNULL);os.remove(p+".mp4")
    with TP(4) as x: list(x.map(ryu,RYU))
for s in E:
    for m in ([c["m"] for c in s["cards"]]+([s["bgm"]] if s.get("bgm") else []) if s["k"] in("board","bars") else [s["m"]]):
        if m["n"]>1: m["n"]=len(os.listdir(m["p"]))
json.dump(E,open("edl.json","w"));json.dump(CC,open("cuts.json","w"));print(len(E),"plans",len(J),"extraits",len(RYU),"scenes Ryuga");[print(*n) for n in note]
