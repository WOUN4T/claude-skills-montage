#!/usr/bin/env bash
# Voir + ecouter une video depuis un lien (TikTok, Reels, YouTube, X, Facebook, Dailymotion, Vimeo, lien direct...) ou un fichier.
# Usage: voir.sh <lien|fichier> [dossier_sortie] [modele_whisper]
# Sorties: video.mp4, info.txt, transcript.txt/json, planche_*.jpg (planches contact 320px), coupes.txt (rythme de montage)
set -uo pipefail
SRC="$1"; OUT="${2:-./vu_$(date +%s)}"; MODEL="${3:-small}"
HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$OUT"; cd "$OUT"
if [ -f "$SRC" ]; then cp "$SRC" video.mp4
else
  ok=0
  # 1) yt-dlp (1800+ sites), qualite <=720p suffisante pour analyser
  yt-dlp -q --no-warnings -f "bv*[height<=720]+ba/b[height<=720]/b" --merge-output-format mp4 \
    --write-info-json --write-subs --write-auto-subs --sub-langs "fr.*,en.*" --convert-subs srt \
    -o "video.%(ext)s" "$SRC" 2>dl_err.txt && ok=1
  # 2) lien direct vers un fichier media
  [ $ok = 0 ] && curl -sfL -m 300 -o video.mp4 "$SRC" && ffprobe -v error video.mp4 >/dev/null 2>&1 && ok=1
  if [ $ok = 0 ]; then echo "ECHEC_TELECHARGEMENT: $(tail -2 dl_err.txt)"; exit 2; fi
fi
# Infos
python3 - <<'PY' > info.txt
import json, glob, subprocess
d = {}
for f in glob.glob("video.info.json"): d = json.load(open(f))
pr = json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate","-of","json","video.mp4"],capture_output=True,text=True).stdout)
v = next((s for s in pr.get("streams",[]) if s.get("width")), {})
for k in ["title","uploader","upload_date","view_count","like_count","comment_count","webpage_url","description"]:
    if d.get(k): print(f"{k}: {str(d[k])[:300]}")
print(f"duree: {float(pr['format']['duration']):.1f}s  taille: {v.get('width')}x{v.get('height')}  fps: {v.get('r_frame_rate')}")
PY
rm -f video.info.json
# Coupes (changements de plan) -> rythme de montage
ffmpeg -v error -i video.mp4 -vf "scale=160:-2,select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > coupes.txt
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
N=$(wc -l < coupes.txt); echo "coupes: $N  soit $(python3 -c "print(round($N/max($D,1),2))") coupes/s" >> info.txt
# Planches contact 6x4, 320px, horodatees (~48 images sur toute la video)
STEP=$(python3 -c "print(max(1, round($D/48)))")
ffmpeg -v error -y -i video.mp4 -vf "fps=1/$STEP,scale=320:-2,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x4" -fps_mode vfr planche_%02d.jpg 2>/dev/null \
 || ffmpeg -v error -y -i video.mp4 -vf "fps=1/$STEP,scale=320:-2,tile=6x4" -fps_mode vfr planche_%02d.jpg
echo "planches: 1 image toutes les ${STEP}s" >> info.txt
# Ecoute: sous-titres de la plateforme sinon whisper local
SRT=$(ls video*.srt 2>/dev/null | head -1)
if [ -n "$SRT" ]; then grep -v -e '^[0-9]*$' -e '-->' -e '^$' "$SRT" | awk '!s[$0]++' > transcript.txt; echo "transcript: sous-titres plateforme" >> info.txt
elif ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 video.mp4 | grep -q .; then
  uv run -q --with faster-whisper --with numpy python3 "$HERE/transcrire.py" video.mp4 . --model "$MODEL" >/dev/null && echo "transcript: whisper $MODEL" >> info.txt
fi
ffmpeg -v info -nostats -i video.mp4 -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | sed 's/^ */loudness /' >> info.txt
echo "OK -> $(pwd)"; cat info.txt; ls planche_*.jpg
