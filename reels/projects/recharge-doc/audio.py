#!/usr/bin/env python3
"""
Sound design + music for the recharge-card documentary.

Places every sound on the same timeline as the Remotion edit (timeline.json),
using the exact key-press / success frames Blender wrote to renders/*.json, and
mixes it with tools/sfx.py into remotion/public/audio/mix.wav.

Scene-relative offsets below mirror remotion/src/Doc.tsx (keep them in sync).
    python3 audio.py
"""
import json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REELS = os.path.dirname(os.path.dirname(HERE))
tl = json.load(open(os.path.join(HERE, "timeline.json")))
S = {s["id"]: s["start"] for s in tl["scenes"]}
DUR = tl["duration"]


def meta(name, default=None):
    p = os.path.join(HERE, "renders", name + ".json")
    return json.load(open(p)) if os.path.exists(p) else (default or {})


cues = []
def cue(t, sfx, gain=1.0, **kw):
    if 0 <= t < DUR:
        cues.append({"t": round(t, 3), "sfx": sfx, "gain": gain, **kw})


rnd = random.Random(7)
# ---------------------------------------------------------------- music (never louder than the effects)
cue(0.0, "score_doc", 0.42)

# ---------------------------------------------------------------- S01 hook: scratch, digit to light, bass transition
a = S["s01"]
cue(a, "room_tone", 0.5, dur=11.5)
cue(a + 0.05, "swish", 0.25)                       # coin glides in
cue(a + 14 / 24, "scratch_long", 0.85, dur=5.4)    # coin on latex (frames 15..142 @ 24 fps)
cue(a + 6.0, "whoosh", 0.22)                       # coin lifts away
cue(a + 7.5 + 40 / 24, "riser", 0.35)              # digit begins to glow
cue(a + 7.5 + 56 / 24, "shimmer", 0.6)             # lifts off as light
cue(S["s02"] - 0.12, "boom", 0.85)                 # cinematic bass transition
cue(S["s02"] - 0.3, "whoosh_long", 0.4)

# ---------------------------------------------------------------- S02 birth of the PIN
a = S["s02"]
cue(a, "server_hum", 0.45, dur=12.3)
for i in range(16):                                # digits lock into the 3D PIN (frames 4 + 1.4 i @ 15 fps)
    cue(a + 3.5 + (4 + i * 1.4 + 8) / 15, "counter", 0.28)
for k in range(10):                                # generator rolling
    cue(a + 5.2 + k * 0.08, "tick", 0.18); cue(a + 6.7 + k * 0.09, "tick", 0.18)
cue(a + 6.1, "buzz", 0.35)                         # duplicate rejected
cue(a + 7.7, "ding", 0.45)                         # unique accepted
cue(a + 8.4, "pop", 0.3)                           # record saved (UNUSED)

# ---------------------------------------------------------------- S03 printing
a = S["s03"]
cue(a, "press_loop", 0.5, dur=9.4)
cue(a + 0.05, "swish", 0.3); cue(a + 3.0, "swish", 0.25)
cue(a + 3.1, "printhead", 0.38)                    # variable-data PIN printer
cue(a + 5.6, "whoosh_down", 0.25)                  # coating roller
cue(a + 7.6 + 3 / 15, "chop", 0.75)                # guillotine
for i in range(10):
    cue(a + 7.6 + (6 + i * 1.1 + 4) / 15 * (1.8 / 2.0), "tick", 0.22)    # cards land on the stack
cue(a + 9.4 + 8 / 15, "swish", 0.3)                # layers separate
cue(a + 9.4 + 32 / 15, "swish", 0.3)               # and reassemble
cue(a + 9.4 + 44 / 15, "pop_low", 0.35)

# ---------------------------------------------------------------- S04 journey
a = S["s04"]
cue(a, "city_amb", 0.4, dur=13.7)
cue(a + 0.3, "truck", 0.35)
for f in (10, 42, 74):                             # card moves on between stops (105 frames over 8.2 s)
    cue(a + (f - 1) / 104 * 8.2, "whoosh_down", 0.2)
for t0 in (0.4, 2.4, 4.7, 6.7):
    cue(a + t0, "pop_low", 0.22)
cue(a + 8.2 + 29 / 59 * 3.5, "card_slide", 0.5)   # card slides across the glass counter
cue(a + 9.8, "tick", 0.3); cue(a + 11.0, "ding", 0.4)   # INACTIVE -> ACTIVE

# ---------------------------------------------------------------- S05 recharge
a = S["s05"]
m5 = meta("s05a", {"press": [[10 + i * 5, c] for i, c in enumerate("*1XX*8413209755623108#")], "call": 128})
press0 = 2.1
name = {"*": "dtmf_star", "#": "dtmf_hash", "X": "dtmf_0"}
for f, ch in m5["press"]:
    cue(a + press0 + (f - 1) / 24, name.get(ch, f"dtmf_{ch}"), 0.5)
call = press0 + (m5["call"] - 1) / 24
cue(a + call, "phone_key_low", 0.5)
cue(a + call + 0.15, "dial_burst", 0.4)
cue(a, "server_hum", 0.18, dur=13.0)
b0 = call - 11 / 15
for i in range(5):                                 # request crosses the network
    cue(a + b0 + (12 + i * 11) / 15, "loading_blip", 0.45)
dbT = b0 + (58 - 12) / 15 + 11 / 15
for i in range(4):
    cue(a + dbT + 0.3 + i * 0.4, "pop_high", 0.32)    # checklist ticks
okT = b0 + 69 / 15 + 1.0
cue(a + okT, "success_chime", 0.55)

# ---------------------------------------------------------------- S06 talktime & data
a = S["s06"]
for i in range(26):
    cue(a + 0.4 + rnd.uniform(0, 4.6), f"coin_clink{1 + i % 5}", rnd.uniform(0.18, 0.4))
for i in range(16):
    cue(a + 0.6 + rnd.uniform(0, 4.4), f"data_blip{1 + i % 4}", rnd.uniform(0.15, 0.3))
cue(a + 2.0, "counter", 0.25); cue(a + 2.4, "counter", 0.25)
succ = 6.5 + 3.8
t = 6.6
while t < succ - 0.1:
    cue(a + t, "loading_blip", 0.3); t += 0.33
cue(a + succ, "success_chime", 0.85)
cue(a + succ + 0.02, "boom", 0.45)                 # satisfying low-frequency impact

# ---------------------------------------------------------------- S07 then & now
a = S["s07"]
cue(a, "room_tone", 0.5, dur=16.0)
cue(a + 13 / 89 * 7.0, "swish", 0.3)               # smartphone slides in
cue(a + 61 / 89 * 7.0, "upi_ding", 0.5)            # UPI: one tap
cue(DUR - 3.9, "pad", 0.3)

out_dir = os.path.join(HERE, "remotion", "public", "audio")
os.makedirs(out_dir, exist_ok=True)
cj = os.path.join(out_dir, "cues.json")
json.dump(cues, open(cj, "w"), indent=1)
subprocess.run([sys.executable, os.path.join(REELS, "tools", "sfx.py"), "mix", cj, os.path.join(out_dir, "mix.wav"), str(DUR)], check=True)
print(len(cues), "cues ->", os.path.join(out_dir, "mix.wav"))
