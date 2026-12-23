#!/bin/bash
# fin.sh images/ son.wav sortie.mp4 : assemblage 30 i/s, -14 LUFS
J=$(ffmpeg -hide_banner -i $2 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep -A12 '{'); g(){ echo "$J" | grep "\"$1\"" | cut -d'"' -f4; }
ffmpeg -v error -y -framerate 30 -i $1/%05d.jpg -i $2 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset)" -ar 48000 -c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $3
