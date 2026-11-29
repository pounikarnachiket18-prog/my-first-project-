"""Build a re-timed edit (e.g. the ~48 s short cut) from the aligned voiceover.

Reads build/vo_timing.json (from align_vo.py), script.json and an edit file (edit_short.json).
The hook (lines 1-4) keeps its timing. From line 5 on, the kept voice segments are sped up and
laid back to back; each explainer scene is stretched/squeezed to last exactly as long as its line,
so picture and narration stay in sync. The 2nd Nokia beep lands while the SMS bubble is on screen.

Writes build/edit.json (timeline for build.mjs + overlay) and build/vo_edit.wav (placed voice).
usage: python3 tools/make_edit.py voice.mp3 edit_short.json
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(HERE, "build")
vo, edit_path = sys.argv[1], sys.argv[2]
E = json.load(open(edit_path))
T = json.load(open(os.path.join(BUILD, "vo_timing.json")))
script = json.load(open(os.path.join(HERE, "script.json")))["lines"]
HOOK_END, BEEP_LEN, AFTER_BEEP = 10.0, 1.05, 0.75
tp, gap, breath = E["tempo"], E["gap"], E["breath"]

def src_segs(i):
    """the i-th line's spoken segments in source-file seconds"""
    l = T["lines"][i]; a0, st, k = l["src"][0], l["start"], T["tempo"][i]
    return [(a0 + (x - st) * k, a0 + (y - st) * k) for x, y in l["segs"]]

pieces = []          # (src_a, src_b, tempo, dst_start)
lines_out = []
# hook lines 1-4: exactly as aligned
for i in range(4):
    l = T["lines"][i]
    pieces.append((l["src"][0], l["src"][1], T["tempo"][i], l["start"]))
    lines_out.append({"start": l["start"], "end": l["end"], "segs": l["segs"], "text": script[i]["roman"]})

knots = [(0.0, HOOK_END)]       # explainer source time -> reel time
cursor = T["lines"][3]["end"] + gap
scene_start = HOOK_END
beep2 = None
for n in range(5, 15):
    keep = E["keep"][str(n)]; s0, s1 = E["scenes"][str(n)]
    segs = [src_segs(n - 1)[k] for k in keep["segs"]]
    t = max(cursor, scene_start + 0.1)
    placed = []
    for a, b in segs:
        L = (b - a) / tp
        placed.append([round(t, 3), round(t + L, 3)]); pieces.append((a, b, tp, t)); t += L + gap
    line_end = placed[-1][1]
    scene_end = line_end + breath
    if n == 13:   # beep while the SMS bubble is up
        b0, b1 = E["sms_bubble_src"]
        for _ in range(4):
            dst_len = (beep2 if beep2 else line_end + 0.1) + BEEP_LEN - scene_start
            sp = (s1 - s0) / dst_len
            bubble_dst = scene_start + (b0 - s0) / sp
            beep2 = max(line_end + 0.1, bubble_dst)
        scene_end = beep2 + AFTER_BEEP
    lines_out.append({"start": placed[0][0], "end": line_end, "segs": placed, "segText": keep["text"], "text": " ".join(keep["text"])})
    knots.append((s1, round(scene_end, 3)))
    cursor = scene_end + (0.0 if n == 13 else gap)
    scene_start = scene_end
EXP_END = scene_start
# end card: last line
keep = E["keep"]["15"]
segs = [src_segs(14)[k] for k in keep["segs"]]
t = EXP_END + 0.25; placed = []
for a, b in segs:
    L = (b - a) / tp
    placed.append([round(t, 3), round(t + L, 3)]); pieces.append((a, b, tp, t)); t += L + gap
lines_out.append({"start": placed[0][0], "end": placed[-1][1], "segs": placed, "segText": keep["text"], "text": " ".join(keep["text"])})
DUR = round(placed[-1][1] + 0.6, 2)

edit = {"HOOK_END": HOOK_END, "EXP_END": round(EXP_END, 3), "DUR": DUR, "map": knots, "sms": [8.3, round(beep2, 3)], "lines": lines_out}
json.dump(edit, open(os.path.join(BUILD, "edit.json"), "w"), indent=1)

fc = []
for i, (a, b, k, st) in enumerate(pieces):
    fc.append(f"[0:a]atrim={max(0, a - 0.03):.3f}:{b + 0.06:.3f},asetpts=PTS-STARTPTS,atempo={k},afade=t=in:d=0.015,"
              f"afade=t=out:st={max(0, (b - a + 0.09) / k - 0.04):.3f}:d=0.04,aresample=48000,adelay={int(st * 1000)}:all=1[p{i}]")
fc.append("".join(f"[p{i}]" for i in range(len(pieces))) + f"amix=inputs={len(pieces)}:normalize=0:duration=longest,apad,atrim=0:{DUR}[out]")
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-filter_complex", ";".join(fc), "-map", "[out]", "-ac", "1", "-ar", "48000",
                    os.path.join(BUILD, "vo_edit.wav")], capture_output=True, text=True)
if r.returncode: print(r.stderr); sys.exit(1)
print(f"edit: hook 0-{HOOK_END}, explainer {HOOK_END}-{EXP_END:.2f}, end card -> {DUR} s; beeps {edit['sms']}")
for (s, d), (s2, d2) in zip(knots, knots[1:]):
    print(f"  src {s:6.2f}-{s2:6.2f} -> reel {d:6.2f}-{d2:6.2f}  speed x{(s2 - s) / (d2 - d):.2f}")
