#!/bin/bash
# Voice treatment, grade, Remotion export and loudness master.  finish.sh FRAMES_DIR PYTHON
set -e; cd "$(dirname "$0")/.."; FR=$1; PY=$2; PUB=remotion/public; mkdir -p $PUB/shots $PUB/narration out
for f in audio/narration/*.mp3; do ffmpeg -v error -y -i $f -af "asetrate=44100*0.955,aresample=48000,atempo=1.047,highpass=f=65,equalizer=f=130:t=q:w=1:g=3.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=140,aecho=0.9:0.5:38|61:0.07|0.04,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000" -ac 2 $PUB/narration/$(basename ${f%.mp3}).wav; done
cp audio/music.wav audio/sfx.wav $PUB/
python3 -c "import json;print('\n'.join(s['id'] for s in json.load(open('edl.json'))['shots'] if s['id']!='BLACK'))" | xargs -P3 -I{} sh -c "[ -f $PUB/shots/{}.mp4 ] || $PY post/post.py {} $FR $PUB/shots/{}.mp4"
