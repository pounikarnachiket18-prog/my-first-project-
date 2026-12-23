#!/bin/bash
# Limit peaks, normalise to about -14 LUFS (linear two-step so the drop keeps its punch).
A="alimiter=limit=0.7:attack=2:release=60:level=false"
I=$(ffmpeg -hide_banner -nostats -i "$1" -vn -af "$A,ebur128" -f null - 2>&1 | awk '/I:/{v=$2}END{print v}'); G=$(python3 -c "print(round(-14-($I),2))")
ffmpeg -v error -y -i "$1" -c:v copy -af "$A,volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$2"; echo "in $I gain $G"
