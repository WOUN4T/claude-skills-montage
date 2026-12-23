"""Telechargement parallele d'images d'un wiki Fandom. python fetch_fandom.py wiki OUTDIR page1 page2 ...  (index.json : n, file, page, w, h)"""
import json,sys,os,urllib.request as U,urllib.parse as P,concurrent.futures as cf
wiki,OUT,pages=sys.argv[1],sys.argv[2],sys.argv[3:]; H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64)"}; API=f"https://{wiki}.fandom.com/api.php?"
raw=lambda u:U.urlopen(U.Request(u,headers=H),timeout=30).read()
get=lambda **k:json.loads(raw(API+P.urlencode(dict(k,format="json"))))
os.makedirs(OUT,exist_ok=True); idx=json.load(open(OUT+"/index.json")) if os.path.exists(OUT+"/index.json") else []; seen={x["file"].replace("_"," ") for x in idx}; todo=[]
def pg(p):
    try: return p,get(action="parse",page=p,prop="images",redirects=1).get("parse",{}).get("images",[])
    except Exception as e: return p,[]
with cf.ThreadPoolExecutor(8) as ex:
    for p,ims in ex.map(pg,pages):
        n=0
        for i in ims:
            f=i.replace("_"," ")
            if f in seen or not f.lower().endswith((".png",".jpg",".jpeg",".webp")) or any(k in f.lower() for k in ("icon","logo","symbol","flag","button","wiki","facebolt","package","sl1500")): continue
            seen.add(f); todo.append((f,p)); n+=1
        print(p,len(ims),"->",n)
def q(ch): return get(action="query",titles="|".join("File:"+f for f,_ in ch),prop="imageinfo",iiprop="url|size",iiurlwidth=1920)["query"]["pages"].values()
info={}
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(q,[todo[i:i+40] for i in range(0,len(todo),40)]):
        for p in r:
            if "imageinfo" in p: info[p["title"][5:]]=p["imageinfo"][0]
todo=[(f,p,info[f]) for f,p in todo if f in info and info[f]["width"]>=440 and info[f]["width"]>info[f]["height"]*.9]
base=max([x["n"] for x in idx],default=-1)+1
def dl(a):
    k,(f,p,i)=a
    try:
        if not os.path.exists(f"{OUT}/{base+k:04d}.img") or os.path.getsize(f"{OUT}/{base+k:04d}.img") < 3000: open(f"{OUT}/{base+k:04d}.img","wb").write(raw(i.get("thumburl") or i["url"]))
        return dict(n=base+k,file=f,page=p,w=i["width"],h=i["height"])
    except Exception as e: return None
with cf.ThreadPoolExecutor(24) as ex: idx+=[r for r in ex.map(dl,enumerate(todo)) if r]
json.dump(idx,open(OUT+"/index.json","w"),ensure_ascii=False); print("total",len(idx),"nouveaux depuis",base)
