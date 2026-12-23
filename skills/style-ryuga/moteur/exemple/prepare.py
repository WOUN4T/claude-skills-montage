"""Cree un petit projet de test complet. python prepare.py DOSSIER"""
import sys, os, json, shutil, subprocess
from PIL import Image
d = sys.argv[1]; h = os.path.dirname(os.path.abspath(__file__))
for x in ("free", "clips", "raw"): os.makedirs(f"{d}/{x}", exist_ok=True)
shutil.copytree(h + "/../fonts", d + "/fonts", dirs_exist_ok=True); shutil.copy(h + "/scenes.py", d)
for k, c in enumerate(((40, 70, 150), (150, 60, 50))): Image.linear_gradient("L").resize((1280, 720)).convert("RGB").point([min(255, int(v * c[j] / 128)) for j in range(3) for v in range(256)]).save(f"{d}/free/demo_{k}.jpg")
json.dump([dict(w=" test", s=.5, e=1.0)], open(d + "/words.json", "w"))
f = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", *a], check=True)
f("testsrc2=s=1280x720:r=30:d=6", "-pix_fmt", "yuv420p", d + "/clips/demo.mp4"); f("sine=f=220:d=12", d + "/voix.mp3")
