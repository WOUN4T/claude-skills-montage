#!/usr/bin/env python3
"""Decoupe une transcription (transcript.json de transcrire.py) en moments de ~1.5-4 s pour poser un visuel par moment.
Usage: python3 -I moments.py transcript.json moments.json [--min 1.5 --max 4]
Chaque moment: {"start","end","texte","requete":"","type":"","file":""} -> Claude remplit requete/type puis file."""
import argparse, json
ap = argparse.ArgumentParser(); ap.add_argument("tr"); ap.add_argument("out")
ap.add_argument("--min", type=float, default=1.5); ap.add_argument("--max", type=float, default=4); a = ap.parse_args()
words = [w for s in json.load(open(a.tr))["segments"] for w in s["words"]]
moms, cur = [], []
for w in words:
    cur.append(w); d = cur[-1]["e"] - cur[0]["s"]
    if d >= a.max or (d >= a.min and w["w"][-1:] in ".!?,;:"):
        moms.append(cur); cur = []
if cur:
    if moms and cur[-1]["e"] - cur[0]["s"] < a.min: moms[-1] += cur
    else: moms.append(cur)
out = [{"start": m[0]["s"], "end": m[-1]["e"], "texte": " ".join(x["w"] for x in m), "requete": "", "type": "", "file": ""} for m in moms]
for i in range(len(out) - 1): out[i]["end"] = out[i + 1]["start"]  # pas de trou entre visuels
if out: out[0]["start"] = 0
json.dump(out, open(a.out, "w"), ensure_ascii=False, indent=1)
for i, m in enumerate(out): print(f'{i:2d} {m["start"]:6.2f}-{m["end"]:6.2f} {m["texte"]}')
