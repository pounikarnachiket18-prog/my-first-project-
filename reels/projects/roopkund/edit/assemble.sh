#!/bin/bash
# assemble.sh FRAMES_DIR PHOTOS_DIR AUDIO.wav OUT.mp4 STEP W H CRF     (STEP 2 = every second frame rendered, 1 = final)
set -e; L=$(mktemp); D=$(cd "$(dirname "$0")" && pwd)
python3 - "$1" "$2" "$5" "$D/../blender/cuts.py" > $L <<'P'
import sys,re,glob,os
fr,ph,step,cuts=sys.argv[1],sys.argv[2],int(sys.argv[3]),open(sys.argv[4]).read(); tot=0
for c,l in re.findall(r"(C\d\d)=\('\w+',[\d.]+,([\d.]+)",cuts):
    n=round(float(l)*30)
    for i in range(0,n,step):
        p=os.path.abspath(f'{fr}/{c}_{i:04d}.jpg')
        if not os.path.exists(p): sys.exit(f'missing {p}')
        d=min(step,n-i); tot+=d; print(f"file '{p}'\nduration {d/30:.6f}")
assert tot==900,tot
P=sorted(glob.glob(ph+'/P_*.jpg')); assert len(P)*step==300,len(P)
for p in P: print(f"file '{os.path.abspath(p)}'\nduration {step/30:.6f}")
print(f"file '{os.path.abspath(P[-1])}'")
P
ffmpeg -v error -y -f concat -safe 0 -i $L -i "$3" -vf "scale=$6:$7:flags=lanczos,setsar=1,fps=30,format=yuv420p" -t 40 -c:v libx264 -preset slow -crf $8 -c:a aac -b:a 192k -movflags +faststart "$4"; rm $L
