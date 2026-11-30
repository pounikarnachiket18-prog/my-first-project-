#!/usr/bin/env python3
"""
Sound for the Just Know It 16:9 documentary (71 s): Hinglish voiceover + score + sound design.

* Voiceover: vo/build/vo_placed.wav (the user's one-take voice, laid on the reel by vo/tools/align_vo.py).
  It is a foreground track: the music and effects duck under it.
* Hook: the user's 16:9 clip keeps its own (quiet) audio, topped with scratch / key tones / blips.
* Nokia SMS beep (user-supplied tone) on both "Recharge Successful" screens, as in the 9:16 reel.
* Just Know It transition cues (riser, hit, ribbon whoosh + boom, chapter swishes, end-card pad/pop/ding).
* No meme sounds in this version.

Everything is placed from timeline.json, then mixed by tools/sfx.py -> remotion/public/audio/mix.wav.
    python3 audio.py
"""
import json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REELS = os.path.dirname(os.path.dirname(HERE))
tl = json.load(open(os.path.join(HERE, "timeline.json")))
S = {s["id"]: s["start"] for s in tl["scenes"]}
EV = {k: {e: S[k] + v for e, v in d.items()} for k, d in tl["events"].items()}   # absolute seconds
DUR, HOOK_END, EXP_END = tl["duration"], tl["hookEnd"], tl["expEnd"]
VO = os.path.join(HERE, "vo", "build", "vo_placed.wav")
SMS = os.path.join(HERE, "assets", "sfx", "nokia_sms.wav")
HOOK = os.path.join(HERE, "assets", "hook", "hook16x9.wav")


def meta(name, default=None):
    p = os.path.join(HERE, "renders_wide", name + ".json")
    return json.load(open(p)) if os.path.exists(p) else (default or {})


def plate(shot):
    return next(p for p in tl["plates"] if p["shot"] == shot and (p["count"] > 1))


def t_of(shot, frame, scene=None):
    """Absolute time at which the edit shows `frame` of a plate (inverse of its speed-ramp map)."""
    p = next(p for p in tl["plates"] if p["shot"] == shot and (scene is None or p["scene"] == scene))
    m = p["map"]
    for (t0, f0), (t1, f1) in zip(m, m[1:]):
        if f1 > f0 and f0 <= frame <= f1:
            return S[p["scene"]] + p["at"] + t0 + (frame - f0) / (f1 - f0) * (t1 - t0)
    return S[p["scene"]] + p["at"] + m[-1][0]


cues = []
def cue(t, sfx, gain=1.0, **kw):
    if 0 <= t < DUR:
        cues.append({"t": round(t, 3), "sfx": sfx, "gain": gain, **kw})
def fg(t, path, gain=1.0, **kw):
    cues.append({"t": round(t, 3), "sfx": os.path.basename(path), "file": path, "gain": gain, "fg": True, **kw})


rnd = random.Random(7)
# ---------------------------------------------------------------- voice, music, beeps
if os.path.exists(VO):
    fg(0.0, VO, 1.0, norm=-14)
cue(0.0, "score_doc70", 0.42)
for t in tl["sms"]:
    if os.path.exists(SMS):
        fg(t, SMS, 0.85)
    else:
        cue(t, "sms_tone", 0.8)

# ---------------------------------------------------------------- hook (user's clip + its actions)
e = EV["s01"]
if os.path.exists(HOOK):
    fg(0.0, HOOK, 2.2)
cue(0.05, "riser_short", 0.3); cue(e["remember"], "hit", 0.4); cue(1.6, "pop_low", 0.3); cue(e["actually"] - 0.05, "swish", 0.4)
cue(0.85, "scratch_long", 0.55, dur=1.75, fade=0.3)
cue(2.75, "pop_low", 0.25); cue(3.2, "swish", 0.28)
keys = "*121*842193057612"
times = [3.6 + i * 0.1 for i in range(5)] + [4.15 + i * 0.13 for i in range(4)] + [4.75 + i * 0.075 for i in range(8)]
names = {"*": "dtmf_star", "#": "dtmf_hash"}
for ch, t in zip(keys, times):
    cue(t, names.get(ch, f"dtmf_{ch}"), 0.3)
cue(5.95, "dtmf_hash", 0.32); cue(6.15, "phone_key_low", 0.3); cue(6.3, "dial_burst", 0.22)
for i in range(4):
    cue(6.45 + i * 0.28, "loading_blip", 0.22)

# ---------------------------------------------------------------- Just Know It transitions
cue(HOOK_END - 0.45, "whoosh", 0.75); cue(HOOK_END, "boom", 0.5)
for st in tl["steps"]:
    cue(st["start"] - 0.15, "swish", 0.32)
for s in tl["scenes"][2:-1]:                      # whip cuts inside the explainer
    cue(s["start"] - 0.25, "whoosh", 0.28)
cue(EXP_END - 0.75, "riser_short", 0.45); cue(EXP_END - 0.45, "whoosh_long", 0.7); cue(EXP_END + 0.3, "boom", 0.7)
cue(EXP_END + 0.35, "pad", 0.35, dur=4.0); cue(EXP_END + 1.8, "pop", 0.6); cue(EXP_END + 2.8, "ding", 0.3)

# ---------------------------------------------------------------- scene beds and actions
e = EV["s02"]
cue(S["s02"], "city_amb", 0.35, dur=4.8); cue(t_of("s04b", 18), "card_slide", 0.45)
cue(S["s02"] + 4.6, "room_tone", 0.45, dur=5.6); cue(e["digits_q"], "pop_low", 0.3)
cue(EV["s03"]["title"], "hit", 0.35); cue(S["s03"], "server_hum", 0.25, dur=5.0)

e = EV["s04"]
cue(S["s04"], "whoosh_long", 0.3); cue(S["s04"], "server_hum", 0.35, dur=5.4)
for j in range(7):
    cue(e["gen1"] + j * 0.09, "tick", 0.16); cue(e["gen2"] + j * 0.08, "tick", 0.16)
cue(e["gen1_v"], "buzz", 0.3); cue(e["gen2_v"], "ding", 0.38); cue(e["record"], "pop", 0.3)

e = EV["s05"]
cue(S["s05"], "press_loop", 0.42, dur=3.0); cue(e["print"] + 0.1, "printhead", 0.32)
cue(e["coat"], "whoosh_down", 0.25); cue(e["separate"], "swish", 0.3); cue(e["rejoin"], "swish", 0.28); cue(e["rejoin"] + 0.5, "pop_low", 0.3)

e = EV["s06"]
cue(S["s06"], "truck", 0.3); cue(S["s06"], "city_amb", 0.25, dur=5.4)
for k in ("op", "dist", "shop"):
    cue(e[k], "pop_low", 0.22)
cue(e["inactive"], "tick", 0.3); cue(e["active"], "ding", 0.38)

e = EV["s07"]
m5 = meta("s05a", {"press": [[10 + i * 5, c] for i, c in enumerate("*1XX*8413209755623108#")], "call": 128})
for f, ch in m5["press"]:
    cue(t_of("s05a", f), {"*": "dtmf_star", "#": "dtmf_hash", "X": "dtmf_0"}.get(ch, f"dtmf_{ch}"), 0.36)
cue(t_of("s05a", m5["call"]), "phone_key_low", 0.4); cue(e["call"] + 0.1, "dial_burst", 0.3)
cue(S["s07"], "server_hum", 0.16, dur=12.3)
for i in range(5):
    cue(e["request"] + i * 0.45, "loading_blip", 0.32)
cue(e["timer"], "riser_short", 0.25)
for k in ("c1", "c2", "c3", "c4"):
    cue(e[k], "pop_high", 0.32)
cue(e["verified"], "success_chime", 0.42)

e = EV["s08"]
for i in range(20):
    cue(S["s08"] + 0.3 + rnd.uniform(0, 3.2), f"coin_clink{1 + i % 5}", rnd.uniform(0.14, 0.3))
for i in range(10):
    cue(S["s08"] + 0.5 + rnd.uniform(0, 3.0), f"data_blip{1 + i % 4}", rnd.uniform(0.12, 0.24))
cue(e["bar"], "swish", 0.3); cue(e["tax"], "pop", 0.28)

e = EV["s09"]
for k in ("w1", "w2", "w3", "w4"):
    cue(e[k], "hit", 0.22)
cue(e["success"], "boom", 0.45); cue(e["success"] + 0.15, "pop", 0.3)

e = EV["s10"]
cue(S["s10"] + 0.4, "swish", 0.3); cue(t_of("s07a", 61, "s10"), "upi_ding", 0.45); cue(e["tags"], "pop", 0.24)

out_dir = os.path.join(HERE, "remotion", "public", "audio")
os.makedirs(out_dir, exist_ok=True)
cj = os.path.join(out_dir, "cues.json")
json.dump(cues, open(cj, "w"), indent=1)
subprocess.run([sys.executable, os.path.join(REELS, "tools", "sfx.py"), "mix", cj, os.path.join(out_dir, "mix.wav"), str(DUR)], check=True)
print(len(cues), "cues ->", os.path.join(out_dir, "mix.wav"), "| voice:", "yes" if os.path.exists(VO) else "MISSING")
