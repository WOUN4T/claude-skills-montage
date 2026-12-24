#!/bin/bash
# rendu.sh DOSSIER SORTIE.mp4 [HD] : 720p par défaut, 1080p avec HD. Reprenable : effacer partsLARGEUR/N.mp4 pour refaire 4 s.
OUT=$(realpath -m "$2"); cd "$1" || exit 1; PY=${PY:-python3}; WD=1280; CRF=21; [ -n "$3" ] && WD=1920 && CRF=19; export WD CRF PORT=${PORT:-8744}
$PY prep.py $WD || exit 1; $PY son.py || exit 1; [ -s fond.png ] || $PY fond.py
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV' EXIT; sleep 1
S=$($PY -c "print($WD/1920)"); N=$($PY -c "from plan import DUR;print(int(DUR*30))"); D=parts$WD; export S N D; mkdir -p $D
seq 0 120 $((N-1)) | xargs -P4 -I{} bash -c 'a={}; b=$((a+120)); [ $b -gt $N ] && b=$N; f=$(printf "%s/%05d" $D $a); [ -s $f.mp4 ] || node morceau.js $a $b $f' > rendu$WD.log 2>&1
grep ERR rendu$WD.log; ls $D/*.mp4 | sed "s/.*\///;s/.*/file '&'/" > $D/l.txt; [ $(wc -l < $D/l.txt) = $(((N+119)/120)) ] || { echo "MANQUE des morceaux"; exit 1; }
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -c copy muet$WD.mp4
J=$(ffmpeg -hide_banner -i son.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep -A12 '{'); g(){ echo "$J" | grep "\"$1\"" | cut -d'"' -f4; }
ffmpeg -v error -y -i muet$WD.mp4 -i son.wav -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=192000,alimiter=limit=0.80:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration -of csv=p=0 "$OUT"
