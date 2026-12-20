#!/usr/bin/env python3
"""Cherche des images/videos gratuites pour un moment de montage et fait une planche contact pour verifier.
Usage: python3 -I chercher.py "requete" --type image|video|perso|anime|clip [--n 8] --out dossier [--fr]
  image : Wikimedia Commons, Openverse, NASA          (libres, licence notee)
  video : Wikimedia Commons (webm), Internet Archive, NASA, Dailymotion
  perso : AniList  -> image officielle d'un personnage de dessin anime/anime (requete = nom du perso)
  anime : AniList  -> affiche/banniere de la serie (requete = titre)
  clip  : Dailymotion + recherche yt-dlp (YouTube/Bilibili si accessibles) -> extraits d'episodes, scenes
Sorties: dossier/candidats.json, dossier/planche.jpg (vignettes numerotees 0..n-1)."""
import argparse, json, os, subprocess, urllib.parse, urllib.request, concurrent.futures as cf
UA = {"User-Agent": "montage-skill/1.0 (usage personnel)"}
def get(url, data=None, hdr=None, t=20):
    import time, urllib.error
    for k in range(2):  # 1 seul nouvel essai poli si 429, en respectant Retry-After (max 8 s)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**UA, **(hdr or {})}), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k: raise
            time.sleep(min(int(e.headers.get("Retry-After", 4) or 4), 8))
def js(url, **k): return json.loads(get(url, **k))
q = lambda s: urllib.parse.quote(s)

def wikimedia(term, n, kind):
    ft = "filetype:video" if kind == "video" else "filetype:bitmap"
    d = js(f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrsearch={q(term+' '+ft)}&gsrlimit={n}&prop=imageinfo&iiprop=url|extmetadata|mime&iiurlwidth=320")
    out = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        out.append({"source": "wikimedia", "titre": p["title"], "url": ii["url"], "thumb": ii.get("thumburl"),
                    "page": ii.get("descriptionurl"), "licence": m.get("LicenseShortName", {}).get("value", "?"),
                    "auteur": m.get("Artist", {}).get("value", "")[:80], "type": "video" if "video" in ii["mime"] else "image"})
    return out
def openverse(term, n):
    d = js(f"https://api.openverse.org/v1/images/?q={q(term)}&page_size={n}")
    return [{"source": "openverse", "titre": r["title"], "url": r["url"], "thumb": r.get("thumbnail") or r["url"],
             "page": r.get("foreign_landing_url"), "licence": f'{r["license"]} {r.get("license_version","")}',
             "auteur": r.get("creator", ""), "type": "image"} for r in d["results"]]
def nasa(term, n, kind):
    d = js(f"https://images-api.nasa.gov/search?q={q(term)}&media_type={'video' if kind=='video' else 'image'}")
    out = []
    for it in d["collection"]["items"][:n]:
        m = it["data"][0]; th = next((l["href"] for l in it.get("links", []) if l.get("rel") == "preview"), None)
        out.append({"source": "nasa", "titre": m["title"], "url": it["href"], "thumb": th, "page": it["href"],
                    "licence": "domaine public NASA", "auteur": m.get("center", ""), "type": kind if kind == "video" else "image"})
    return out
def archive_img(term, n):
    d = js(f"https://archive.org/advancedsearch.php?q={q(term)}+AND+mediatype:image&fl[]=identifier&fl[]=title&fl[]=licenseurl&rows={n}&output=json")
    return [{"source": "archive", "titre": r.get("title", ""), "url": f"https://archive.org/download/{r['identifier']}/__ia_thumb.jpg",
             "thumb": f"https://archive.org/services/img/{r['identifier']}", "page": f"https://archive.org/details/{r['identifier']}",
             "licence": r.get("licenseurl", "a verifier"), "auteur": "", "type": "image"} for r in d["response"]["docs"]]
def pexels(term, n, kind):  # cle gratuite optionnelle: PEXELS_API_KEY
    k = os.environ.get("PEXELS_API_KEY")
    if not k: return []
    base = "https://api.pexels.com/videos/search" if kind == "video" else "https://api.pexels.com/v1/search"
    d = js(f"{base}?query={q(term)}&per_page={n}&orientation=portrait", hdr={"Authorization": k})
    if kind == "video":
        return [{"source": "pexels", "titre": v["url"].rstrip("/").split("/")[-1], "url": max(v["video_files"], key=lambda f: (f.get("height") or 0) <= 1920 and (f.get("height") or 0))["link"],
                 "thumb": v["image"], "page": v["url"], "licence": "Pexels (libre)", "auteur": v["user"]["name"], "type": "video"} for v in d["videos"]]
    return [{"source": "pexels", "titre": p.get("alt", ""), "url": p["src"]["large2x"], "thumb": p["src"]["medium"], "page": p["url"],
             "licence": "Pexels (libre)", "auteur": p["photographer"], "type": "image"} for p in d["photos"]]
def pixabay(term, n, kind):  # cle gratuite optionnelle: PIXABAY_API_KEY
    k = os.environ.get("PIXABAY_API_KEY")
    if not k: return []
    d = js(f"https://pixabay.com/api/{'videos/' if kind=='video' else ''}?key={k}&q={q(term)}&per_page={max(n,3)}")
    if kind == "video":
        return [{"source": "pixabay", "titre": h["tags"], "url": h["videos"]["medium"]["url"], "thumb": h["videos"]["tiny"].get("thumbnail") or h["videos"]["tiny"]["url"],
                 "page": h["pageURL"], "licence": "Pixabay (libre)", "auteur": h["user"], "type": "video"} for h in d["hits"]]
    return [{"source": "pixabay", "titre": h["tags"], "url": h["largeImageURL"], "thumb": h["webformatURL"], "page": h["pageURL"],
             "licence": "Pixabay (libre)", "auteur": h["user"], "type": "image"} for h in d["hits"]]
def archive(term, n):
    d = js(f"https://archive.org/advancedsearch.php?q={q(term)}+AND+mediatype:movies&fl[]=identifier&fl[]=title&fl[]=licenseurl&rows={n}&output=json")
    return [{"source": "archive", "titre": r.get("title", ""), "url": f"https://archive.org/details/{r['identifier']}",
             "thumb": f"https://archive.org/services/img/{r['identifier']}", "page": f"https://archive.org/details/{r['identifier']}",
             "licence": r.get("licenseurl", "a verifier"), "auteur": "", "type": "video"} for r in d["response"]["docs"]]
def dailymotion(term, n):
    d = js(f"https://api.dailymotion.com/videos?search={q(term)}&fields=title,url,thumbnail_360_url,duration,owner.screenname&limit={n}")
    return [{"source": "dailymotion", "titre": r["title"], "url": r["url"], "thumb": r["thumbnail_360_url"], "page": r["url"],
             "licence": "droits reserves (extrait court, credit)", "auteur": r.get("owner.screenname", ""),
             "duree": r["duration"], "type": "video"} for r in d["list"]]
def ytsearch(term, n, prefix):
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "--flat-playlist", "-J", f"{prefix}{n}:{term}"], capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError(r.stderr.strip()[-150:])
    return [{"source": {"ytsearch": "youtube", "bilisearch": "bilibili"}.get(prefix, prefix), "titre": e.get("title", ""), "url": e.get("url") or e.get("webpage_url"),
             "thumb": (e.get("thumbnails") or [{}])[-1].get("url"), "page": e.get("url"), "licence": "droits reserves (extrait court, credit)",
             "auteur": e.get("channel", ""), "duree": e.get("duration"), "type": "video"} for e in json.loads(r.stdout).get("entries", [])]
def anilist(term, n, kind):
    if kind == "perso":
        g = '{Page(perPage:%d){characters(search:%s){name{full} image{large} siteUrl media(perPage:1){nodes{title{romaji}}}}}}' % (n, json.dumps(term))
    else:
        g = '{Page(perPage:%d){media(search:%s){title{romaji english} coverImage{extraLarge} bannerImage siteUrl}}}' % (n, json.dumps(term))
    d = js("https://graphql.anilist.co", data=json.dumps({"query": g}).encode(), hdr={"Content-Type": "application/json"})["data"]["Page"]
    out = []
    for c in d.get("characters", []):
        serie = (c["media"]["nodes"] or [{}])[0].get("title", {}).get("romaji", "")
        out.append({"source": "anilist", "titre": f'{c["name"]["full"]} ({serie})', "url": c["image"]["large"], "thumb": c["image"]["large"],
                    "page": c["siteUrl"], "licence": "image officielle (fan usage, credit)", "auteur": serie, "type": "image"})
    for m in d.get("media", []):
        for u in [m["coverImage"]["extraLarge"], m.get("bannerImage")]:
            if u: out.append({"source": "anilist", "titre": m["title"]["english"] or m["title"]["romaji"], "url": u, "thumb": u,
                              "page": m["siteUrl"], "licence": "image officielle (fan usage, credit)", "auteur": "", "type": "image"})
    return out

ap = argparse.ArgumentParser(); ap.add_argument("requete"); ap.add_argument("--type", default="image")
ap.add_argument("--n", type=int, default=8); ap.add_argument("--out", required=True); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); t, n, r = a.type, a.n, a.requete
jobs = {"image": [lambda: wikimedia(r, n, "image"), lambda: openverse(r, n), lambda: nasa(r, 3, "image"), lambda: archive_img(r, 4),
                  lambda: pexels(r, n, "image"), lambda: pixabay(r, n, "image")],
        "video": [lambda: wikimedia(r, n, "video"), lambda: archive(r, n), lambda: nasa(r, 3, "video"), lambda: dailymotion(r, n),
                  lambda: pexels(r, n, "video"), lambda: pixabay(r, n, "video")],
        "perso": [lambda: anilist(r, n, "perso")], "anime": [lambda: anilist(r, n, "anime")],
        "clip": [lambda: dailymotion(r, n), lambda: ytsearch(r, n, "ytsearch"), lambda: ytsearch(r, n, "bilisearch")]}[t]
res, err = [], []
with cf.ThreadPoolExecutor(6) as ex:
    for f in [ex.submit(j) for j in jobs]:
        try: res += f.result()
        except Exception as e: err.append(str(e)[:120])
res = [x for x in res if x.get("url")][: n * 2]
for x in err: print("source indisponible (bascule auto):", x)
# Vignettes + planche numerotee
def th(i_x):
    i, x = i_x; p = f"{a.out}/_t{i:02d}.jpg"
    try:
        open(p + ".src", "wb").write(get(x["thumb"] or x["url"], t=20))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p + ".src", "-frames:v", "1", "-vf",
                        f"scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,drawtext=text='{i}':x=6:y=6:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.7", p], check=True)
        os.remove(p + ".src"); return p
    except Exception: return None
with cf.ThreadPoolExecutor(8) as ex: thumbs = list(ex.map(th, enumerate(res)))
for x, p in zip(res, thumbs): x["vignette_ok"] = bool(p)
json.dump(res, open(f"{a.out}/candidats.json", "w"), ensure_ascii=False, indent=1)
ok = [p for p in thumbs if p]
if ok:
    cols = 4; rows = (len(ok) + cols - 1) // cols
    ins = sum([["-i", p] for p in ok], [])
    pad = "".join(f"[{i}:v]" for i in range(len(ok)))
    fl = f"{pad}xstack=inputs={len(ok)}:layout=" + "|".join(f"{(i%cols)*320}_{(i//cols)*180}" for i in range(len(ok))) + ":fill=black"
    if len(ok) == 1: fl = "[0:v]null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fl, "-frames:v", "1", f"{a.out}/planche.jpg"], check=True)
    for p in ok: os.remove(p)
for i, x in enumerate(res): print(f'{i:2d} [{x["source"]}/{x["type"]}] {x["titre"][:60]} | {x["licence"]}')
print(f"-> {a.out}/planche.jpg ({len(ok)} vignettes), {a.out}/candidats.json")
