#!/usr/bin/env python3
"""Telecharge un candidat choisi (numero de la planche) en media pret pour integrer_medias.py.
Usage: python3 -I prendre.py dossier/candidats.json NUM sortie.(mp4|jpg) [--debut 12.5 --duree 3]
 - image: telechargee puis convertie en jpg.
 - video (Dailymotion, YouTube, Archive, Wikimedia...): yt-dlp ne telecharge que la section demandee (rapide), 720p max, sans audio.
Ajoute la ligne de credit dans credits.txt a cote de la sortie."""
import argparse, json, os, subprocess, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("cands"); ap.add_argument("num", type=int); ap.add_argument("sortie")
ap.add_argument("--debut", type=float, default=0); ap.add_argument("--duree", type=float, default=4); a = ap.parse_args()
c = json.load(open(a.cands))[a.num]; os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
if c["type"] == "image":
    tmp = a.sortie + ".src"
    open(tmp, "wb").write(urllib.request.urlopen(urllib.request.Request(c["url"], headers={"User-Agent": "montage-skill/1.0 (usage personnel)"}), timeout=60).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-frames:v", "1", "-q:v", "2", a.sortie], check=True); os.remove(tmp)
else:
    fin = a.debut + a.duree; tmp = a.sortie + ".dl.mp4"
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*[height<=720]/b[height<=720]/b", "--download-sections", f"*{a.debut}-{fin}",
                        "--force-keyframes-at-cuts", "--merge-output-format", "mp4", "-o", tmp, c["url"]])
    if r.returncode:  # fichier direct (Wikimedia webm, NASA, Pexels...) sinon source bloquee -> autre candidat
        if not c["url"].lower().split("?")[0].endswith((".mp4", ".webm", ".mov", ".ogv", ".m4v")):
            raise SystemExit(f"SOURCE_BLOQUEE ({c['source']}): prendre un autre numero de la planche ou demander le clip a l'utilisateur")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.debut), "-t", str(a.duree), "-i", c["url"], "-an", "-c:v", "libx264", "-crf", "20", tmp], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-an", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", a.sortie], check=True); os.remove(tmp)
open(os.path.join(os.path.dirname(os.path.abspath(a.sortie)), "credits.txt"), "a").write(
    f'{os.path.basename(a.sortie)}: {c["titre"]} - {c.get("auteur","")} - {c["licence"]} - {c["page"]}\n')
print("OK", a.sortie)
