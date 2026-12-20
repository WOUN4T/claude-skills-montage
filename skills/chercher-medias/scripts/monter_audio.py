#!/usr/bin/env python3
"""Audio seul -> video verticale 1080x1920: un visuel plein ecran par moment + sous-titres mot par mot + -14 LUFS.
Usage: python3 -I monter_audio.py audio.(mp3|wav) moments.json sortie.mp4 [--transcript transcript.json] [--brouillon]
moments.json: [{"start","end","file", "from":0 (optionnel, debut dans le clip)}] ; images = leger zoom lent, clips = recadres.
--brouillon: 540x960 rapide pour validation avant le rendu final."""
import argparse, json, os, subprocess, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("moments"); ap.add_argument("out")
ap.add_argument("--transcript"); ap.add_argument("--brouillon", action="store_true"); a = ap.parse_args()
W, H = (540, 960) if a.brouillon else (1080, 1920); FPS = 30
ms = [m for m in json.load(open(a.moments)) if m.get("file")]
tmp = tempfile.mkdtemp(); parts = []
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.audio], capture_output=True, text=True).stdout)
if ms: ms[-1]["end"] = max(ms[-1]["end"], dur)  # le dernier visuel tient jusqu'a la fin de l'audio
for i, m in enumerate(ms):
    d = max(m["end"] - m["start"], 0.2); p = f"{tmp}/p{i:03d}.mp4"
    img = m["file"].lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    if img:
        n = int(d * FPS) + 1
        vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
              f"zoompan=z='1+0.08*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS}")
        cmd = ["-loop", "1", "-t", f"{d}", "-i", m["file"]]
    else:
        vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},tpad=stop_mode=clone:stop_duration={d}"
        cmd = ["-ss", f"{m.get('from', 0)}", "-i", m["file"]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd, "-vf", vf + ",setsar=1,format=yuv420p", "-t", f"{d}", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", p], check=True)
    parts.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
vf = "null"
if a.transcript:  # sous-titres dynamiques mot par mot (ASS), gros, centre-bas, mot actif en jaune
    words = [w for s in json.load(open(a.transcript))["segments"] for w in s["words"]]
    fs = int(H * 0.05)
    ass = ["[Script Info]", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginV",
           f"Style: S,DejaVu Sans,{fs},&H00FFFFFF,&H00000000,&H80000000,1,1,{max(2,fs//12)},2,2,{int(H*0.25)}", "", "[Events]",
           "Format: Layer,Start,End,Style,Text"]
    t = lambda x: f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    for k in range(0, len(words), 3):  # groupes de 3 mots
        g = words[k:k+3]
        for j, w in enumerate(g):
            end = g[j+1]["s"] if j + 1 < len(g) else w["e"]
            txt = " ".join(("{\\c&H00FFFF&\\fscx110\\fscy110}" + x["w"].upper() + "{\\r}") if x is w else x["w"].upper() for x in g)
            ass.append(f"Dialogue: 0,{t(w['s'])},{t(end)},S,{txt}")
    open(f"{tmp}/s.ass", "w").write("\n".join(ass) + "\n"); vf = f"ass={tmp}/s.ass"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-i", a.audio,
                "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-map", "0:v", "-map", "1:a", "-shortest",
                "-c:v", "libx264", "-crf", "23" if a.brouillon else "18", "-preset", "veryfast" if a.brouillon else "medium",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
print("OK ->", a.out)
