#!/usr/bin/env python3
"""Build timing.json.
  timing.py                    estimated timing, before a voiceover exists
  timing.py voice.wav a,b,...  real timing: start-end pairs per line, e.g. 0.2-4.1,4.6-9.0
"""
import json, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
lines = json.loads((P / "lines.json").read_text())
out = []
if len(sys.argv) > 2:
    pairs = [tuple(map(float, x.split("-"))) for x in sys.argv[2].split(",")]
    assert len(pairs) == len(lines), f"need {len(lines)} pairs, got {len(pairs)}"
else:
    pairs, t = [], 0.25
    for l in lines:
        n = len(l["text"].replace("…", " ").split())
        d = n / 3.1 + 0.18 * l["text"].count(".")
        pairs.append((t, t + d)); t += d + 0.22
for l, (a, b) in zip(lines, pairs):
    out.append({**l, "start": round(a, 3), "end": round(b, 3)})
dur = round(out[-1]["end"] + 0.9, 2)
(P / "timing.json").write_text(json.dumps({"duration": dur, "lines": out}, ensure_ascii=False, indent=1))
print(dur, [(o["id"], o["start"]) for o in out])
