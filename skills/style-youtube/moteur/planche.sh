# ex.sh nom : planche exacte, une image toutes les 3 s
ffmpeg -v error -y -threads 1 -skip_frame noref -i src/$1.mp4 -an -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t,2.96)',scale=112:63,drawtext=text='%{eif\:t\:d}':fontcolor=yellow:borderw=2:fontsize=13:x=1:y=1,tile=16x29" -fps_mode passthrough -q:v 3 ex/$1_%d.jpg
