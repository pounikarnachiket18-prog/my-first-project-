#!/usr/bin/env python3
"""
Master timeline (v3: 16:9, 71 s) for the recharge-card documentary.

One source of truth for the Remotion edit and the sound mix:
  * scene lengths (fixed, total 70 s)
  * the condensed Hinglish narration (on-screen) and its timing
  * every 3D plate: which Blender shot, when, and its time-remap (speed ramps)
  * camera moves applied in the edit (punch-ins, crash zooms, drifts)
  * key events (impacts, reveals, transitions) used for graphics and sound

    python3 timeline.py      -> timeline.json
"""
import json, os

FPS = 30

# ------------------------------------------------------------------ scenes (seconds)
DUR = {"s01": 10.0, "s02": 9.0, "s03": 10.0, "s04": 10.5, "s05": 11.0, "s06": 9.0, "s07": 11.5}
TITLES = {"s01": "The Hook", "s02": "The Birth of the PIN", "s03": "Printed & Hidden", "s04": "The Journey",
          "s05": "The Recharge", "s06": "Talktime & Data", "s07": "Then & Now"}

# ------------------------------------------------------------------ narration (condensed for 70 s; Hinglish kept)
CAPTIONS = {
    "s01": [],  # hook = the user's own clip (scratch -> dial -> Recharge Successful), played clean
    "s02": [(0.4, "Yeh recharge number aata *kahaan* se tha?"), (2.8, "Telecom company ka computer *unique PINs* banata tha."),
            (5.2, "Har PIN ka apna *record* — taaki code *do baar* use na ho.")],
    "s03": [(0.4, "Phir PINs coupons par *print* hote the,"), (2.9, "upar se *silver coating* lagti thi."),
            (5.4, "Number card par tha… lekin scratch kiye bina *chhupa* rehta tha.")],
    "s04": [(0.4, "Cards company se *distributors* tak,"), (2.6, "phir chhoti *mobile shops* tak pahunchte the."),
            (5.4, "Kuch systems mein sale se pehle card *active* nahi hota tha —"), (8.9, "chori ka card? *Bekaar.*")],
    "s05": [(0.4, "Ab sabse *interesting* part."), (1.9, "Scratch karke hum ek *special number* dial karte the."),
            (5.2, "Request network se operator ke *recharge system* tak jaati thi,"), (8.2, "jahan *PIN aur mobile number* verify hote the.")],
    "s06": [(0.4, "Verify hote hi amount account mein *credit* —"), (2.6, "kabhi *talktime*, kabhi *data*."),
            (4.2, "Aur phir woh message jiska intezaar tha…"), (6.4, "*Recharge Successful!*")],
    "s07": [(0.4, "Yeh sab *kuch hi seconds* mein ho jaata tha."), (2.75, "Aaj *UPI* se ek tap."),
            (4.2, "Lekin woh scratch ka excitement… *kuch alag hi tha,* hai na?")],
}

# ------------------------------------------------------------------ 3D plates with speed ramps
# map = [[scene-relative seconds, plate frame], ...]  (piecewise linear: steeper = faster)
# cam = [[t, scale, x, y, rot], ...]  2D camera moves in the edit (eased); motion blur follows speed
PLATES = {
    "s01": [],  # no Blender plates: the hook is assets/hook/hook_source.mp4
    "s02": [
        dict(shot="s02a", count=53, at=0.0, dur=2.1, map=[[0, 1], [0.35, 12], [1.6, 53], [2.1, 53]],
             cam=[[0, 1.35, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [1.6, 1.12, 0, 0, 0], [2.1, 1.5, 0, 0, 0]]),
        dict(shot="s02b", count=60, at=2.0, dur=7.45, map=[[0, 1], [2.6, 60], [7.45, 60]],
             cam=[[0, 1.32, -110, 0, -2], [0.45, 1.14, -110, 0, 0], [7.45, 1.16, -120, 0, 0]]),  # 16:9: PIN shifted left of the generator panel
    ],
    "s03": [
        dict(shot="s03a", count=45, at=0.0, dur=1.75, map=[[0, 1], [1.7, 45]], cam=[[0, 1.2, 60, 0, 0], [0.4, 1.02, 0, 0, 0], [1.75, 1.08, -30, 0, 0]]),
        dict(shot="s03b", count=60, at=1.7, dur=2.25, map=[[0, 1], [2.2, 60]], cam=[[0, 1.18, 0, 0, 0], [0.3, 1.0, 0, 0, 0], [2.25, 1.1, 0, 30, 0]]),
        dict(shot="s03c", count=48, at=3.9, dur=1.7, map=[[0, 1], [1.65, 48]], cam=[[0, 1.25, 0, 0, 3], [0.3, 1.04, 0, 0, 0], [1.7, 1.12, 0, 0, 0]]),
        dict(shot="s03d", count=30, at=5.55, dur=1.55, map=[[0, 1], [1.5, 30]], cam=[[0, 1.15, 0, 0, 0], [0.25, 1.0, 0, 0, 0], [1.55, 1.06, 0, 0, 0]]),
        dict(shot="s03e", count=45, at=7.05, dur=3.4, map=[[0, 1], [2.9, 45], [3.4, 45]], cam=[[0, 1.2, 0, 0, 0], [0.35, 1.0, 0, 0, 0], [3.4, 1.03, 0, 0, 0]]),
    ],
    "s04": [
        dict(shot="s04a", count=105, at=0.0, dur=5.9, map=[[0, 1], [0.6, 10], [1.4, 32], [2.0, 42], [2.9, 64], [3.5, 74], [5.3, 105], [5.9, 105]],
             cam=[[0, 1.3, 0, 0, 0], [0.5, 1.0, 0, 0, 0], [5.9, 1.0, 0, 0, 0]]),
        dict(shot="s04b", count=60, at=5.85, dur=4.7, map=[[0, 1], [0.8, 30], [2.3, 60], [4.7, 60]],
             cam=[[0, 1.25, 0, 0, 0], [0.35, 1.0, 0, 0, 0], [2.3, 1.0, 0, 0, 0], [2.6, 1.12, 0, -30, 0], [4.7, 1.16, 0, -40, 0]]),
    ],
    "s05": [  # split screen: top = phone, bottom = network model
        dict(shot="s05a", count=144, at=0.0, dur=11.0, map=[[0, 1], [1.2, 1], [4.9, 128], [5.6, 144], [11.0, 144]], half="top",
             cam=[[0, 1.2, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [4.9, 1.08, 0, 0, 0], [5.1, 1.0, 0, 0, 0], [11.0, 1.04, 0, 0, 0]]),
        dict(shot="s05b", count=120, at=0.0, dur=11.0, map=[[0, 1], [4.4, 1], [4.4 + 46 / 15 / 1.6, 58], [8.2, 70], [9.4, 120], [11.0, 120]], half="bottom",
             cam=[[0, 1.0, 0, 0, 0], [11.0, 1.05, 0, 0, 0]]),
    ],
    "s06": [
        dict(shot="s06a", count=75, at=0.0, dur=4.15, map=[[0, 1], [3.4, 75], [4.15, 75]], cam=[[0, 1.25, 0, 0, 0], [0.4, 1.0, 0, 0, 0], [4.15, 1.1, 0, 0, 0]]),
        dict(shot="s06b", count=72, at=4.1, dur=4.95, map=[[0, 1], [2.35, 25], [4.95, 72]],
             cam=[[0, 1.0, 0, 0, 0], [2.25, 1.08, 0, 0, 0], [2.4, 1.26, 0, 0, 0], [4.95, 1.3, 0, 0, 0]]),
    ],
    "s07": [
        dict(shot="s07a", count=90, at=0.0, dur=11.5, map=[[0, 1], [4.6, 90], [11.5, 90]], cam=[[0, 1.25, 0, 0, 0], [0.5, 1.0, 0, 0, 0], [11.5, 1.1, 0, 0, 0]]),
    ],
}

# ------------------------------------------------------------------ key events (scene-relative seconds)
EVENTS = {
    "s01": dict(scratched=2.75, dial=3.6, processing=6.45, success=7.6),  # moments in the user's hook clip
    "s02": dict(dolly=0.0, pin_lock=2.4, gen1=3.3, gen1_v=4.2, gen2=4.6, gen2_v=5.5, record=6.0),
    "s03": dict(cut1=1.7, cut2=3.9, chop=5.55 + 3 / 15 * (1.5 / 1.5), cut3=5.55, layers=7.05, separate=7.05 + 8 / 15 * (2.9 / 3.0), rejoin=7.05 + 32 / 15 * (2.9 / 3.0)),
    "s04": dict(stop1=1.4, stop2=2.9, arrive=5.3, shop=5.85, slide=5.85 + 1.2, inactive=7.0, active=8.2),
    "s05": dict(dial0=1.2, call=4.9, request=4.4 + 11 / 15 / 1.6, db=4.4 + 46 / 15 / 1.6, verified=8.6),
    "s06": dict(fill=0.2, success=4.1 + 2.35),
    "s07": dict(slide=0.9, upi=0.0 + 61 / 89 * 4.6, tags=4.9, endcard=7.2, memories=7.95, meme=7.95 - 0.27),  # meme: user clip, "Matlab" lands on the memories line
}


def build():
    t = 0.0
    scenes, captions, plates, events = [], [], [], {}
    for sid, d in DUR.items():
        scenes.append({"id": sid, "title": TITLES[sid], "start": round(t, 3), "end": round(t + d, 3)})
        chunks = CAPTIONS[sid]
        for i, (c0, text) in enumerate(chunks):
            c1 = chunks[i + 1][0] - 0.12 if i + 1 < len(chunks) else (EVENTS[sid]["endcard"] - 0.1 if sid == "s07" else d - 0.25)
            captions.append({"scene": sid, "text": text, "start": round(t + c0, 3), "end": round(t + c1, 3)})
        for p in PLATES[sid]:
            plates.append({"scene": sid, **p})
        events[sid] = {k: round(v, 3) for k, v in EVENTS[sid].items()}
        t += d
    return {"fps": FPS, "duration": round(t, 3), "scenes": scenes, "captions": captions, "plates": plates, "events": events}


if __name__ == "__main__":
    tl = build()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json"), "w") as f:
        json.dump(tl, f, indent=1, ensure_ascii=False)
    words = sum(len(c["text"].replace("*", "").split()) for c in tl["captions"])
    for s in tl["scenes"]:
        print(f'{s["id"]} {s["title"]:22s} {s["start"]:6.2f} -> {s["end"]:6.2f}')
    print("total", tl["duration"], "s;", words, "caption words")
