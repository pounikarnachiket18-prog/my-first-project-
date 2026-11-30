#!/usr/bin/env python3
"""
Sound design + music for the recharge-card documentary (70 s cut).

Every cue is placed from timeline.json: scene starts, events and the plates' speed-ramp
maps, so sounds land on the exact plate frame shown in the edit (e.g. each Nokia key
press). Mixed by tools/sfx.py into remotion/public/audio/mix.wav.

The SMS arrival uses the user-supplied Nokia message tone (assets/sfx/nokia_sms.wav,
cut from the uploaded MP3; not committed). If it is missing, an original chime is used.
    python3 audio.py
"""
import json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REELS = os.path.dirname(os.path.dirname(HERE))
tl = json.load(open(os.path.join(HERE, "timeline.json")))
S = {s["id"]: s["start"] for s in tl["scenes"]}
EV = tl["events"]
DUR = tl["duration"]
SMS = os.path.join(HERE, "assets", "sfx", "nokia_sms.wav")


def meta(name, default=None):
    p = os.path.join(HERE, "renders", name + ".json")
    return json.load(open(p)) if os.path.exists(p) else (default or {})


def plate(shot):
    return next(p for p in tl["plates"] if p["shot"] == shot)


def t_of(shot, frame):
    """Scene-relative time at which the edit shows `frame` of a plate (inverse of its speed-ramp map)."""
    p = plate(shot)
    m = p["map"]
    for (t0, f0), (t1, f1) in zip(m, m[1:]):
        if f1 > f0 and f0 <= frame <= f1:
            return p["at"] + t0 + (frame - f0) / (f1 - f0) * (t1 - t0)
    return p["at"] + m[-1][0]


cues = []
def cue(t, sfx, gain=1.0, **kw):
    if 0 <= t < DUR:
        cues.append({"t": round(t, 3), "sfx": sfx, "gain": gain, **kw})


rnd = random.Random(7)
# ---------------------------------------------------------------- music bed
cue(0.0, "score_doc70", 0.4)

# ---------------------------------------------------------------- transitions: whip whoosh + impact + chapter slam
for sid in ["s02", "s03", "s04", "s05", "s06", "s07"]:
    a = S[sid]
    cue(a - 0.28, "whoosh", 0.42)
    cue(a - 0.02, "hit", 0.38)
    cue(a + 0.2, "pop_low", 0.3)          # chapter title slams in

# ---------------------------------------------------------------- S01 hook: the user's clip with its own audio
a = S["s01"]
HOOK = os.path.join(HERE, "assets", "hook", "hook16x9.wav")   # user-supplied 16:9 clip (not committed)
if os.path.exists(HOOK):
    cues.append({"t": a, "sfx": "hook", "file": HOOK, "gain": 3.5, "fg": True})
# its own audio is quiet, so the actions get the reel's sound design too (foreground: not ducked)
def hk(t, sfx, gain, **kw):
    cues.append({"t": round(a + t, 3), "sfx": sfx, "gain": gain, "fg": True, **kw})
hk(0.15, "swish", 0.3)                                           # coin comes in
hk(0.85, "scratch_long", 0.75, dur=1.75, fade=0.3)               # coin scratches the silver panel
hk(2.75, "pop_low", 0.3)                                         # PIN revealed
hk(3.2, "swish", 0.32)                                           # phone picked up
keys = "*121*842193057612"                                       # what the screen shows, in time with the taps
times = [3.6 + i * 0.1 for i in range(5)] + [4.15 + i * 0.13 for i in range(4)] + [4.75 + i * 0.075 for i in range(8)]
names = {"*": "dtmf_star", "#": "dtmf_hash"}
for ch, t in zip(keys, times):
    hk(t, names.get(ch, f"dtmf_{ch}"), 0.38)
hk(5.95, "dtmf_hash", 0.42)                                      # '#'
hk(6.15, "phone_key_low", 0.4); hk(6.3, "dial_burst", 0.3)       # send
for i in range(4):
    hk(6.45 + i * 0.28, "loading_blip", 0.3)                     # PROCESSING...
hk(7.6, "success_chime", 0.55)                                   # RECHARGE SUCCESSFUL
hk(7.62, "pop_high", 0.3)
cue(S["s02"] - 0.08, "boom", 0.6)                                # into the explanation

# ---------------------------------------------------------------- S02 birth of the PIN
a = S["s02"]; e = EV["s02"]
cue(a, "server_hum", 0.42, dur=9.3)
cue(a + 0.3, "whoosh_long", 0.35)                                # fast dolly down the aisle
for i in range(16):                                              # digits lock into the 3D PIN
    cue(a + e["pin_lock"] - 0.3 + i * 0.07, "counter", 0.24)
for j in range(9):                                               # generator rolling
    cue(a + e["gen1"] + j * 0.09, "tick", 0.18); cue(a + e["gen2"] + j * 0.09, "tick", 0.18)
cue(a + e["gen1_v"], "buzz", 0.35)                               # duplicate rejected
cue(a + e["gen2_v"], "ding", 0.45)                               # unique accepted
cue(a + e["record"] + 0.2, "pop", 0.3)                           # record saved (UNUSED)

# ---------------------------------------------------------------- S03 printing
a = S["s03"]; e = EV["s03"]
cue(a, "press_loop", 0.5, dur=7.2)
for c in ("cut1", "cut2", "cut3"):
    cue(a + e[c] - 0.12, "swish", 0.32)
cue(a + e["cut1"] + 0.2, "printhead", 0.38)                      # variable-data PIN printer
cue(a + e["cut2"] + 0.1, "whoosh_down", 0.25)                    # coating roller
cue(a + e["chop"], "chop", 0.75)                                 # guillotine
for i in range(8):
    cue(a + e["chop"] + 0.35 + i * 0.11, "tick", 0.2)            # cards land on the stack
cue(a + e["separate"], "swish", 0.32)                            # layers separate
cue(a + e["rejoin"], "swish", 0.3)                               # and reassemble
cue(a + e["rejoin"] + 0.75, "pop_low", 0.35)

# ---------------------------------------------------------------- S04 journey
a = S["s04"]; e = EV["s04"]
cue(a, "city_amb", 0.4, dur=10.6)
cue(a + 0.2, "truck", 0.32)
for t0 in (0.6, e["stop1"], e["stop2"], e["arrive"] - 0.4):
    cue(a + t0 - 0.2, "whoosh_down", 0.22); cue(a + t0, "pop_low", 0.22)
cue(a + t_of("s04b", 18), "card_slide", 0.5)                     # card slides across the counter
cue(a + e["inactive"], "tick", 0.3)
cue(a + e["active"], "ding", 0.42)                               # INACTIVE -> ACTIVE

# ---------------------------------------------------------------- S05 recharge (key presses on the shown frames)
a = S["s05"]; e = EV["s05"]
m5 = meta("s05a", {"press": [[10 + i * 5, c] for i, c in enumerate("*1XX*8413209755623108#")], "call": 128})
names = {"*": "dtmf_star", "#": "dtmf_hash", "X": "dtmf_0"}
for f, ch in m5["press"]:
    cue(a + t_of("s05a", f), names.get(ch, f"dtmf_{ch}"), 0.48)
cue(a + t_of("s05a", m5["call"]), "phone_key_low", 0.5)
cue(a + e["call"] + 0.15, "dial_burst", 0.4)
cue(a, "server_hum", 0.18, dur=11.2)
for i in range(5):                                               # request crosses the network
    cue(a + e["request"] + i * 0.42, "loading_blip", 0.42)
for i in range(4):
    cue(a + e["db"] + 0.3 + i * 0.3, "pop_high", 0.32)           # checklist ticks
cue(a + e["verified"], "success_chime", 0.5)

# ---------------------------------------------------------------- S06 talktime & data, then the SMS
a = S["s06"]; e = EV["s06"]
for i in range(24):
    cue(a + 0.3 + rnd.uniform(0, 3.4), f"coin_clink{1 + i % 5}", rnd.uniform(0.18, 0.4))
for i in range(14):
    cue(a + 0.5 + rnd.uniform(0, 3.2), f"data_blip{1 + i % 4}", rnd.uniform(0.15, 0.3))
cue(a + 1.6, "counter", 0.25); cue(a + 2.0, "counter", 0.25)
MEMES = os.path.join(HERE, "assets", "sfx", "memes")   # user-supplied meme clips m01..m10 (not committed)
if not os.path.exists(os.path.join(MEMES, "m06.wav")):    # m06's beeps replace the "please wait" blips
    t = 4.4
    while t < e["success"] - 0.7:
        cue(a + t, "loading_blip", 0.28); t += 0.33
sms_t = a + e["success"] - 0.55
if os.path.exists(SMS):
    cues.append({"t": round(sms_t, 3), "sfx": "nokia_sms", "file": SMS, "gain": 0.95})
else:
    cue(sms_t, "sms_tone", 0.8)
cue(a + e["success"], "boom", 0.5)                               # low impact under the stamp
cue(a + e["success"] + 0.15, "pop", 0.35)

# ---------------------------------------------------------------- S07 then & now
a = S["s07"]; e = EV["s07"]
cue(a, "room_tone", 0.5, dur=11.5)
cue(a + e["slide"], "swish", 0.3)                                # smartphone slides in
cue(a + e["upi"], "upi_ding", 0.5)                               # UPI: one tap
cue(a + e["tags"], "pop", 0.25); cue(a + e["tags"] + 0.25, "pop_high", 0.25)
cue(a + e["endcard"], "whoosh_down", 0.25)
cue(a + e["endcard"] + 0.3, "pad", 0.22)
MEME = os.path.join(HERE, "assets", "sfx", "alag_level_meme.wav")   # user clip, not committed
if os.path.exists(MEME):
    cues.append({"t": round(a + e["meme"], 3), "sfx": "alag_level_meme", "file": MEME, "norm": -15, "fg": True})

# ---------------------------------------------------------------- meme sounds (user-supplied), each on a story beat
# (clip, global time, source offset, length, fade, loudness): times are anchored to timeline events
def M(clip, t, off=0.0, dur=None, fade=0.25, norm=-17.0, why=""):
    f = os.path.join(MEMES, clip + ".wav")
    if os.path.exists(f):
        c = {"t": round(t, 3), "sfx": clip, "file": f, "off": off, "fade": fade, "norm": norm, "fg": True, "why": why}
        if dur:
            c["dur"] = dur
        cues.append(c)

E1, E2, E3, E4, E5, E6, E7 = (EV[k] for k in ("s01", "s02", "s03", "s04", "s05", "s06", "s07"))
M("m02", S["s02"] + E2["pin_lock"] - 1.22, dur=2.9, fade=0.6, norm=-19, why="Among Us reveal: bass hit as the 3D PIN locks in")
M("m08", S["s02"] + E2["gen1_v"], norm=-15, why="duplicate PIN rejected")
M("m04", S["s03"] + 0.4, dur=3.4, fade=0.6, norm=-20, why="music under the printing montage")
M("m03", S["s03"] + E3["chop"] - 0.08, norm=-16, why="bass blast on the guillotine")
M("m05", S["s04"] + 0.35, off=0.19, dur=3.6, fade=0.6, norm=-20, why="music under the map journey")
M("m01", S["s04"] + 8.95, dur=1.6, fade=0.3, why="'chori ka card? Bekaar.'")
M("m09", S["s05"] + E5["call"] + 0.35, dur=0.95, fade=0.1, why="'Hello? chacha?' as the call connects")
M("m07", S["s06"] + 0.3, dur=3.2, fade=0.4, norm=-18, why="over the talktime/data fill")
M("m06", S["s06"] + 4.0, dur=1.7, fade=0.15, norm=-14, why="beeps as the 'Please wait' loading")
M("m10", S["s07"] + E7["tags"] - 0.75, dur=3.4, fade=0.7, norm=-19, why="dramatic sting on 'Lekin woh scratch ka excitement'")

out_dir = os.path.join(HERE, "remotion", "public", "audio")
os.makedirs(out_dir, exist_ok=True)
cj = os.path.join(out_dir, "cues.json")
json.dump(cues, open(cj, "w"), indent=1)
subprocess.run([sys.executable, os.path.join(REELS, "tools", "sfx.py"), "mix", cj, os.path.join(out_dir, "mix.wav"), str(DUR)], check=True)
print(len(cues), "cues ->", os.path.join(out_dir, "mix.wav"), "| SMS tone:", "user file" if os.path.exists(SMS) else "fallback")
