#!/bin/bash
# assemble.sh FRAMES_DIR PHOTOS_DIR AUDIO.wav OUT.mp4 IN_FPS W H CRF
set -e; L=$(mktemp); n=0
for q in S1 S2 S3 S4 S5A S5B; do for f in $1/${q}_[0-9]*.jpg; do echo "file '$f'"; echo "duration $(python3 -c "print(1/$5)")"; done; done > $L
for f in $2/P_*.jpg; do echo "file '$f'"; echo "duration $(python3 -c "print(1/$5)")"; done >> $L
echo "file '$f'" >> $L
ffmpeg -v error -y -f concat -safe 0 -i $L -i $3 -vf "scale=$6:$7:flags=lanczos,setsar=1,fps=30,format=yuv420p" -t 40 -c:v libx264 -preset slow -crf $8 -c:a aac -b:a 192k -movflags +faststart "$4"; rm $L
