#!/usr/bin/env python3
# Usage: integrer_medias.py brouillon.mp4 cues.json sortie.mp4
# cues.json: [{"start":0,"end":4.6,"file":"medias/a.mp4","from":12}] (video ou jpg/png/webp)
# Medias dans la zone centrale (entre titre et sous-titres), son des extraits coupe, voix -14 LUFS, 1080x1920.
import json, subprocess, sys
base, cues_path, out = sys.argv[1:4]
cues = json.load(open(cues_path))
W, H, X, Y, B = 480, 420, 30, 305, 6
a = ["ffmpeg", "-v", "error", "-y", "-i", base]
for c in cues:
    d = c["end"] - c["start"]
    if c["file"].lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        a += ["-loop", "1", "-t", f"{d}", "-i", c["file"]]
    else:
        a += ["-ss", f"{c.get('from', 0)}", "-t", f"{d}", "-i", c["file"]]
f = ["[0:v]scale=540:960,setsar=1[v0]"]
for i, c in enumerate(cues, 1):
    s, e = c["start"], c["end"]
    f.append(f"[{i}:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
             f"pad={W+2*B}:{H+2*B}:{B}:{B}:white,setpts=PTS-STARTPTS+{s}/TB,format=yuva420p[m{i}]")
    f.append(f"[v{i-1}][m{i}]overlay={X-B}:{Y-B}:eof_action=pass:enable='between(t,{s},{e})'[v{i}]")
f.append(f"[v{len(cues)}]scale=1080:1920:flags=lanczos,format=yuv420p[vo]")
f.append("[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
a += ["-filter_complex", ";".join(f), "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264",
      "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
subprocess.run(a, check=True)
print("OK ->", out)
