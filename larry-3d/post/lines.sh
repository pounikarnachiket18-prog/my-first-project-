#!/bin/bash
# Cut raju_full.mp3 into trimmed lines: lines.sh OUT_DIR
S=(0 3.004082 5.355102 7.235918 10.475102 15.307755 21.028571 26.592653 33.358367 39.157551 44.8 49.319184 53.603265 56.920816 61.831837 66.115918 68.884898 74.997551 79.124898 83.565714 86.413061)
D=$(cd "$(dirname "$0")/../audio" && pwd); mkdir -p "$1"; T="silenceremove=start_periods=1:start_threshold=-42dB"
for i in $(seq 0 19); do ffmpeg -v error -y -i "$D/raju_full.mp3" -af "atrim=${S[i]}:${S[i+1]},asetpts=N/SR/TB,$T,areverse,$T,areverse" -ac 1 -ar 48000 "$1/L$i.wav"; done
