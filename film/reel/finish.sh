#!/bin/bash
# finish.sh FRAMES_DIR PYTHON : grade every shot, assemble the action reel, master loudness.
set -e; cd "$(dirname "$0")/.."; FR=$1; PY=$2; PUB=remotion/public/reel; mkdir -p $PUB/{shots,brand} out; cp brand/* $PUB/brand/; cp reel/{music,sfx}.wav $PUB/
export EDL=$PWD/reel/edl.json
python3 -c "import json;[print(s['id']) for s in json.load(open('reel/edl.json'))['shots'] if s['id']!='BLACK']" | xargs -P3 -I{} sh -c "test -f $PUB/shots/{}.mp4 || $PY post/post.py {} $FR $PUB/shots/{}.mp4"
cd remotion; npx remotion render src/index.ts ActionReel ../out/reel_raw.mp4 --codec=h264 --crf=17 --audio-bitrate=320k --concurrency=4 --browser-executable=/opt/pw-browsers/chromium --log=error; cd ..
bash reel/master.sh out/reel_raw.mp4 out/operation-sindoor-action-reel.mp4
