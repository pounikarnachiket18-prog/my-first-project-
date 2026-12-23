#!/bin/bash
# Render the action cut with the upgraded scenes. render.sh FRAMES_DIR PYTHON [jobs]; FILM_TEX = generated textures. Resumable.
H="$(cd "$(dirname "$0")/.." && pwd)"; FR=$1; PY=$2; J=${3:-4}; mkdir -p "$FR/log"
for i in D7 D8 E2 C3 G3 E5 I2 D4 D5 D6 E1 E4b D2 D3 E3 E4 C4 B3 B5 H2 G5 G6 F1 F2 F4 I3 B7 B6 G4 G1 G2 H1 H3 I1 A2 A5 A4 C1 B2 C2 C5 C6 F3; do echo $i; done |
 xargs -P$J -I{} sh -c '"$1" "$2/blender/shots2.py" {} --edl "$2/reel/edl.json" --out "$0" --threads 1 >> "$0/log/{}.log" 2>&1 && echo "done {}" || echo "FAIL {}"' "$FR" "$PY" "$H"
