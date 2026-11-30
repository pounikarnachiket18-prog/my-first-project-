#!/usr/bin/env python3
"""
Master timeline (v4: Just Know It, 16:9, 71 s, Hinglish voiceover).

The voiceover is the master clock. vo/tools/align_vo.py places the user's one-take Hinglish
voiceover (vo/voiceover_hinglish.mp3, the same take as the 9:16 Just Know It reel) on the reel
timeline -> vo/build/vo_timing.json + vo_placed.wav. This file lays the scenes, 3D plates
(with speed ramps), 2D camera moves and graphic events on top of those line timings, so every
graphic lands on its spoken phrase. Captions are the voiceover lines (word-by-word, in Doc.tsx).

    python3 vo/tools/align_vo.py vo/voiceover_hinglish.mp3 --reel=71 --beep1=7.65
    python3 timeline.py      -> timeline.json
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
DUR = 71.0
HOOK_END = 10.4      # ribbon wipe hook -> explainer
EXP_END = 66.6       # ribbon wipe explainer -> end card

# ------------------------------------------------------------------ scenes (absolute seconds)
SCENES = [
    ("s01", "Hook", 0.0, HOOK_END),
    ("s02", "India, 2008", HOOK_END, 20.2),
    ("s03", "Title", 20.2, 25.1),
    ("s04", "Step 01 · Born in a computer", 25.1, 30.45),
    ("s05", "Step 02 · Printed & hidden", 30.45, 35.7),
    ("s06", "Step 03 · Switched on in transit", 35.7, 41.15),
    ("s07", "Steps 04-05 · The dial, the check", 41.15, 53.45),
    ("s08", "Step 06 · Talktime or data?", 53.45, 59.2),
    ("s09", "Step 07 · The reply", 59.2, 62.35),
    ("s10", "Then & now", 62.35, EXP_END),
    ("s11", "End card", EXP_END, DUR),
]
START = {s[0]: s[2] for s in SCENES}

# ------------------------------------------------------------------ 3D plates (scene-relative)
# map = [[t, plate frame], ...] piecewise linear (steeper = faster); cam = [[t, scale, x, y, rot], ...]
PLATES = {
    "s02": [
        dict(shot="s04b", count=60, at=0.0, dur=4.7, map=[[0, 1], [4.7, 60]],
             cam=[[0, 1.25, 0, 0, 0], [0.5, 1.04, 0, 0, 0], [4.7, 1.12, 0, -20, 0]]),
        dict(shot="s07a", count=90, at=4.6, dur=5.2, map=[[0, 1], [5.2, 1]],   # the desk before the phone slides in
             cam=[[0, 1.3, 0, 0, 0], [0.5, 1.12, 0, 0, 0], [5.2, 1.24, -40, -30, 0]]),
    ],
    "s03": [dict(shot="s02a", count=53, at=0.0, dur=4.9, map=[[0, 1], [4.9, 6]], cam=[[0, 1.1, 0, 0, 0], [4.9, 1.2, 0, 0, 0]])],
    "s04": [
        dict(shot="s02a", count=53, at=0.0, dur=1.55, map=[[0, 6], [1.5, 53]], cam=[[0, 1.2, 0, 0, 0], [1.2, 1.08, 0, 0, 0], [1.55, 1.4, 0, 0, 0]]),
        dict(shot="s02b", count=60, at=1.45, dur=3.9, map=[[0, 1], [2.0, 60], [3.9, 60]],
             cam=[[0, 1.32, -110, 0, -2], [0.45, 1.14, -110, 0, 0], [3.9, 1.18, -120, 0, 0]]),
    ],
    "s05": [
        dict(shot="s03b", count=60, at=0.0, dur=1.6, map=[[0, 1], [1.6, 60]], cam=[[0, 1.2, 0, 0, 0], [0.3, 1.0, 0, 0, 0], [1.6, 1.1, 0, 20, 0]]),
        dict(shot="s03c", count=48, at=1.55, dur=1.45, map=[[0, 1], [1.4, 48]], cam=[[0, 1.25, 0, 0, 3], [0.3, 1.04, 0, 0, 0], [1.45, 1.12, 0, 0, 0]]),
        dict(shot="s03e", count=45, at=2.95, dur=2.35, map=[[0, 1], [0.45, 8], [1.6, 32], [2.35, 45]], cam=[[0, 1.2, 0, 0, 0], [0.3, 1.0, 0, 0, 0], [2.35, 1.05, 0, 0, 0]]),
    ],
    "s06": [
        dict(shot="s04a", count=105, at=0.0, dur=5.5, map=[[0, 1], [0.4, 10], [1.2, 42], [2.1, 74], [3.0, 105], [5.5, 105]],
             cam=[[0, 1.3, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [3.0, 1.0, 0, 0, 0], [5.5, 1.08, 0, 30, 0]]),
    ],
    "s07": [  # split: phone left, network right
        dict(shot="s05a", count=144, at=0.0, dur=12.3, map=[[0, 1], [0.25, 1], [3.2, 128], [3.6, 144], [12.3, 144]], half="left",
             cam=[[0, 1.2, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [3.2, 1.08, 0, 0, 0], [3.4, 1.0, 0, 0, 0], [12.3, 1.05, 0, 0, 0]]),
        dict(shot="s05b", count=120, at=0.0, dur=12.3, map=[[0, 1], [3.2, 1], [3.5, 11], [5.9, 58], [11.9, 70], [12.3, 120]], half="right",
             cam=[[0, 1.0, 0, 0, 0], [12.3, 1.05, 0, 0, 0]]),
    ],
    "s08": [dict(shot="s06a", count=75, at=0.0, dur=5.75, map=[[0, 1], [3.6, 75], [5.75, 75]], cam=[[0, 1.25, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [5.75, 1.1, 0, 0, 0]])],
    "s09": [dict(shot="s06b", count=72, at=0.0, dur=3.15, map=[[0, 1], [2.54, 25], [3.15, 40]],
                 cam=[[0, 1.0, 0, 0, 0], [2.4, 1.08, 0, 0, 0], [2.56, 1.26, 0, 0, 0], [3.15, 1.3, 0, 0, 0]])],
    "s10": [dict(shot="s07a", count=90, at=0.0, dur=4.25, map=[[0, 1], [3.0, 90], [4.25, 90]], cam=[[0, 1.25, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [4.25, 1.08, 0, 0, 0]])],
}

# ------------------------------------------------------------------ events (absolute seconds, from the voiceover phrases)
EV = {
    "s01": dict(remember=0.6, actually=4.7, actually_out=7.35, success=7.65),
    "s02": dict(episode=HOOK_END + 0.45, digits_q=18.4),
    "s03": dict(title=20.45),
    "s04": dict(gen1=26.9, gen1_v=27.6, gen2=27.9, gen2_v=28.55, record=29.4),
    "s05": dict(print=30.6, coat=32.0, layers=33.4, separate=33.85, rejoin=35.0),
    "s06": dict(op=35.8, dist=36.55, shop=37.35, inactive=37.3, active=39.7),
    "s07": dict(dial=41.4, call=44.35, request=44.55, step05=47.35, timer=47.55, db=48.9,
                c1=49.9, c2=50.5, c3=51.3, c4=52.45, verified=53.05),
    "s08": dict(counters=53.7, bar=55.6, tax=57.35),
    "s09": dict(w1=59.26, w2=59.85, w3=60.45, w4=61.05, success=61.74),
    "s10": dict(tags=63.6),
    "s11": dict(),
}
STEPS = [  # (number, plain, italic, scene start)
    ("01", "Born in a", "computer", 25.1), ("02", "Printed &", "hidden", 30.45), ("03", "Switched on", "in transit", 35.7),
    ("04", "The", "dial", 41.15), ("05", "The", "check", 47.35), ("06", "Talktime", "or data?", 53.45), ("07", "The", "reply", 59.2),
]


def build():
    vo = json.load(open(os.path.join(HERE, "vo", "build", "vo_timing.json")))
    script = json.load(open(os.path.join(HERE, "vo", "script.json")))["lines"]
    lines = [{"text": s["roman"].replace("Just Know It", "Just Know It"), "start": v["start"], "end": v["end"], "segs": v["segs"]}
             for s, v in zip(script, vo["lines"])]
    scenes, plates, events = [], [], {}
    for sid, title, a, b in SCENES:
        scenes.append({"id": sid, "title": title, "start": a, "end": b})
        for p in PLATES.get(sid, []):
            plates.append({"scene": sid, **p})
        events[sid] = {k: round(v - a, 3) for k, v in EV[sid].items()}   # scene-relative
    return {"fps": FPS, "duration": DUR, "hookEnd": HOOK_END, "expEnd": EXP_END, "scenes": scenes, "plates": plates,
            "events": events, "steps": [{"n": n, "a": a, "b": b, "start": s} for n, a, b, s in STEPS],
            "vo": lines, "sms": vo["sms"]}


if __name__ == "__main__":
    tl = build()
    with open(os.path.join(HERE, "timeline.json"), "w") as f:
        json.dump(tl, f, indent=1, ensure_ascii=False)
    for s in tl["scenes"]:
        print(f'{s["id"]} {s["title"]:36s} {s["start"]:6.2f} -> {s["end"]:6.2f}')
    print("total", tl["duration"], "s;", len(tl["vo"]), "voiceover lines; SMS beeps at", tl["sms"])
