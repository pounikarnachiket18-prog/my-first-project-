#!/bin/bash
# Render every shot's needed frames (resumable: finished frames are skipped).
# render_film.sh FRAMES_DIR PYTHON [jobs]   with FILM_TEX pointing at the generated textures
H="$(cd "$(dirname "$0")" && pwd)"; FR=$1; PY=$2; J=${3:-4}; mkdir -p "$FR/log"
python3 -c "import json;[print(s['id'],s['frames']) for s in json.load(open('$H/edl.json'))['shots'] if s['id']!='BLACK']" |
 xargs -P$J -L1 sh -c '"$1" "$2/blender/shots2.py" "$3" --frames 0 "$4" --out "$0" --threads 1 > "$0/log/$3.log" 2>&1 && echo "done $3" || echo "FAIL $3"' "$FR" "$PY" "$H"
