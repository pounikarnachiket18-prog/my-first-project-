#!/bin/bash
# render_all.sh OUT FPS PCT SAMPLES [JOBS] : render every shot, JOBS at a time. Finished frames are kept, so it can be re-run.
D=$(cd "$(dirname "$0")" && pwd); O=$1; mkdir -p "$O/log"; PY=${PY:-python}
echo K1 B1 I1 M1 A2 Z1 E1 O1 G1 J1 C2 D2 H1 Q2 N1 D1 C1 E2 P2 G2 F1 O2 H2 Q1 F3 F2 P1 A3 O3 A1 | tr ' ' '\n' | THREADS=${THREADS:-2} xargs -P ${5:-2} -I{} sh -c "$PY $D/blender/film.py {} $O --fps $2 --pct $3 --samples $4 > $O/log/{}.log 2>&1 || echo FAILED {}"
