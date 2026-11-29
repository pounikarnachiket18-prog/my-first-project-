#!/usr/bin/env python3
"""
Master timeline for the recharge-card documentary.

The approved Hinglish narration (shown as on-screen text for now) drives the
timing, exactly as a voiceover would: every line stays up long enough to read,
and each scene is as long as its lines. Writes timeline.json, which is read by
the Remotion edit (remotion/src) and by the sound mix (audio.py).

    python3 timeline.py
"""
import json, os

FPS = 30
READ_WPS = 3.75    # brisk subtitle pace (~17 chars/s) for on-screen Hinglish
GAP = 0.12         # breath between lines

# scene id -> (title, narration chunks). Text is the approved voiceover, word for word.
SCENES = [
    ("s01", "The Hook", [
        "Aaj phone mein recharge karna sirf ek tap ka kaam hai.",
        "Lekin yaad hai woh zamaana?",
        "Jab phone recharge karne ke liye humein ek chhota sa card khareedna padta tha…",
        "aur phir shuru hota tha *asli process!*",
    ]),
    ("s02", "The Birth of the PIN", [
        "Lekin sabse pehle, yeh recharge number aata kahaan se tha?",
        "Telecom company ka computer randomly *unique recharge PINs* generate karta tha.",
        "Har PIN ka apna *record* hota tha,",
        "taaki ek hi code ko baar-baar use na kiya ja sake.",
    ]),
    ("s03", "Printed & Hidden", [
        "Phir in PINs ko recharge coupons par *print* kiya jaata tha.",
        "Upar se ek special *silver coating* laga di jaati thi.",
        "Matlab, number card par maujood toh tha…",
        "lekin jab tak tum use scratch nahi karte, tab tak woh *chhupa* rehta tha.",
    ]),
    ("s04", "The Journey", [
        "Ab yeh cards company se *distributors* tak,",
        "aur distributors se chhoti-chhoti *mobile shops* tak pahunchte the.",
        "Aur kuch systems mein, sale se pehle card *active* nahi hota tha.",
        "Isliye bina valid activation wala card kisi ke haath lag bhi jaaye, toh uska koi faayda nahi.",
    ]),
    ("s05", "The Recharge", [
        "Ab aata tha sabse interesting part.",
        "Card scratch karne ke baad hum apne phone se ek *special number* dial karte the.",
        "Humara request telecom network ke through operator ke *recharge system* tak pahunchta tha.",
        "Wahan *PIN aur mobile number verify* kiye jaate the.",
    ]),
    ("s06", "Talktime & Data", [
        "Verification successful hote hi recharge amount tumhare account mein *credit* ho jaata tha.",
        "Kabhi milta tha *talktime*, kabhi *data balance*.",
        "Aur phir screen par woh message aata tha, jiska hum sab intezaar karte the…",
        "*Recharge Successful!*",
    ]),
    ("s07", "Then & Now", [
        "Aur yeh poora process sirf kuch seconds mein complete ho jaata tha.",
        "Aaj *UPI* se ek tap mein recharge ho jaata hai.",
        "Lekin woh scratch karne ka excitement…",
        "aur recharge successful hone ka intezaar…",
        "kuch alag hi tha, hai na?",
    ]),
]

# minimum scene lengths so the 3D action is never cut short (seconds)
MIN_SCENE = {"s01": 11.5, "s02": 11.0, "s03": 11.5, "s04": 11.5, "s05": 12.0, "s06": 10.0, "s07": 9.0}
END_CARD = 3.5     # "Technology changed. But some memories remain."


def words(t):
    return len(t.replace("*", "").split())


def build():
    t = 0.0
    scenes, captions = [], []
    for sid, title, chunks in SCENES:
        start = t
        need = sum(max(1.3, words(c) / READ_WPS + 0.3) + GAP for c in chunks)
        dur = max(need, MIN_SCENE[sid])
        if sid == "s07":
            dur += END_CARD
        # spread captions over the scene (scaled up if the scene is longer than needed)
        avail = dur - (END_CARD if sid == "s07" else 0) - 0.3
        scale = max(1.0, avail / need)
        c0 = start + 0.3
        for c in chunks:
            d = (max(1.3, words(c) / READ_WPS + 0.3)) * scale
            captions.append({"scene": sid, "text": c, "start": round(c0, 2), "end": round(c0 + d, 2)})
            c0 += d + GAP * scale
        scenes.append({"id": sid, "title": title, "start": round(start, 2), "end": round(start + dur, 2)})
        t = start + dur
    return {"fps": FPS, "duration": round(t, 2), "scenes": scenes, "captions": captions}


if __name__ == "__main__":
    tl = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json")
    with open(out, "w") as f:
        json.dump(tl, f, indent=1, ensure_ascii=False)
    for s in tl["scenes"]:
        print(f'{s["id"]} {s["title"]:22s} {s["start"]:6.2f} -> {s["end"]:6.2f}  ({s["end"] - s["start"]:.1f}s)')
    print("total", tl["duration"], "s")
