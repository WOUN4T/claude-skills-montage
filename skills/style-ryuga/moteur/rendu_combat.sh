#!/bin/bash
# rendu_combat.sh DOSSIER SORTIE.mp4 [HD]  : 12 morceaux, 4 a la fois, reprenable ; son mixe (voix + musique 0.10, -14 LUFS)
OUTF=$(realpath -m "$2"); T="$(cd "$(dirname "$0")" && pwd)"; cd "$1" || exit 1; export HD=${3:+1} OPENBLAS_NUM_THREADS=1 PY=${PY:-python3} E=$T/style_combat.py D=parts${3:+HD}
mkdir -p $D aV/render_tmp; export N=$($PY $E cues.json --cues | awk '{print $3}')
one(){ i=$1; [ -s $D/$i.mp4 ] && exit 0; $PY $E $D/t$i.mp4 $((i*N/12)) $(((i+1)*N/12)) 2>$D/$i.log && mv $D/t$i.mp4 $D/$i.mp4; }
export -f one; seq 0 11 | xargs -P4 -I{} bash -c 'one {}'
[ $(ls $D/[0-9]*.mp4 | wc -l) = 12 ] || { echo MANQUE; tail -3 $D/*.log; exit 1; }
for i in $(seq 0 11); do echo "file $D/$i.mp4"; done > l$D.txt; ffmpeg -v error -y -f concat -i l$D.txt -c copy m$D.mp4
if [ ! -s aV/t.mp4 ]; then ffmpeg -v error -y -i voix.mp3 -ar 44100 vfull.wav; (cd aV && $PY $T/p26_audio.py ../vfull.wav ../m$D.mp4 t.mp4 ../cues.json); fi
ffmpeg -v error -y -i m$D.mp4 -i aV/t.mp4 -map 0:v -map 1:a -c:v libx264 -profile:v high -pix_fmt yuv420p -crf $([ -n "$3" ] && echo 19 || echo 22) -preset fast -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$OUTF"
ls -la "$OUTF"; ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,duration -of csv=p=0 "$OUTF"
