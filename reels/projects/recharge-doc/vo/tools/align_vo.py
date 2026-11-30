"""Align a one-take ElevenLabs voiceover to the lines in script.json, with no speech model.

1. ffmpeg silencedetect splits the take into speech segments.
2. A dynamic program groups consecutive segments into the script's lines. A line can hold at most
   (its internal pauses + 1) segments (counting । ? ! , and …). The cost prefers each line's length to
   match its syllable count, and prefers line breaks at the longer silences.
3. Each line starts at its slot in the reel (script.json start) or right after the previous line, with one
   global tempo (as close to 1.0x as fits), keeping the voice clear of the two Nokia beeps.

Writes build/vo_timing.json (per-line start/end in reel seconds, for the captions) and
build/vo_placed.wav (the voice laid out on the reel timeline).

usage: python3 tools/align_vo.py voice.mp3 [--report] [--reel=71]
"""
import json, math, re, subprocess, sys, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # = vo/ in recharge-doc
BUILD = os.path.join(HERE, "build"); os.makedirs(BUILD, exist_ok=True)
vo = sys.argv[1]
script = json.load(open(os.path.join(HERE, "script.json")))["lines"]
REEL_END = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--reel=")), "71"))

def run(a): return subprocess.run(a, capture_output=True, text=True)
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vo]).stdout)
log = run(["ffmpeg", "-hide_banner", "-i", vo, "-af", "silencedetect=n=-38dB:d=0.3", "-f", "null", "-"]).stderr
ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
# speech segments = gaps between silences
edges = []
t = 0.0
for a, b in zip(ss, se + [dur] * (len(ss) - len(se))):
    if a - t > 0.08: edges.append((t, a))
    t = b
if dur - t > 0.08: edges.append((t, dur))
segs = edges
gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]

def syl(txt):   # rough syllable weight from Devanagari: consonants + independent vowels
    return len(re.findall(r"[अ-औक-हक़-य़]", txt)) or 1
def maxsegs(txt):
    return 1 + len(re.findall(r"।|\?|!|,|\.\.\.|…", txt.rstrip("।?! ")))
W = [syl(l["deva"]) for l in script]
CAP = [maxsegs(l["deva"]) + 1 for l in script]   # +1 slack for an unexpected breath
speech = sum(b - a for a, b in segs)
k = speech / sum(W)
N, M = len(script), len(segs)
INF = 1e18
best = [[INF] * (M + 1) for _ in range(N + 1)]; prev = [[0] * (M + 1) for _ in range(N + 1)]
best[0][0] = 0
for i in range(1, N + 1):
    for j in range(1, M + 1):
        for c in range(1, min(CAP[i - 1], j) + 1):
            p = j - c
            if best[i - 1][p] >= INF: continue
            sp = sum(segs[x][1] - segs[x][0] for x in range(p, j))
            cost = math.log(sp / (W[i - 1] * k)) ** 2
            if j < M: cost -= 0.6 * min(gaps[j - 1], 1.0)     # reward breaking at a long silence
            if best[i - 1][p] + cost < best[i][j]: best[i][j] = best[i - 1][p] + cost; prev[i][j] = p
groups = []
j = M
for i in range(N, 0, -1):
    p = prev[i][j]; groups.append((p, j)); j = p
groups.reverse()
lines = [(segs[a][0], segs[b - 1][1]) for a, b in groups]

# place on the reel timeline: one global tempo (as gentle as possible), lines start at their slot
# or right after the previous line; the hook must finish before the first beep (8.3 s, the success
# screen); the second beep follows line 13 ("Scratch. Dial. Check. Credit.") while the SMS bubble is up.
BEEP1, BEEP_LEN, BEEP2_MIN, BEEP2_MAX, GAP, LEAD, AFTER_BEEP = 8.3, 0.75, 61.69, 62.6, 0.15, 0.6, 0.75
BEEP1 = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--beep1=")), BEEP1))   # recharge-doc 16:9: success screen at 7.65 s
def layout(tempo):
    out, cursor, beeps = [], 0.3, [BEEP1]
    for i, (a, b) in enumerate(lines):
        L = (b - a) / tempo[i]
        if i < 3: st = cursor                                 # hook lines run back to back
        else: st = max(script[i]["start"] - LEAD, cursor)    # may lead its scene by up to LEAD s
        if i == 3: st = max(st, BEEP1 + BEEP_LEN)            # "Par ye actually..." after beep 1
        if i == 13:                                          # beep 2 follows line 13
            b2 = min(max(BEEP2_MIN, cursor - GAP + 0.1), BEEP2_MAX); beeps.append(b2)
            st = max(st, b2 + AFTER_BEEP)
        out.append((st, st + L, a, b)); cursor = st + L + (0.3 if i < 3 else GAP)
    return out, beeps
tempo = [1.0] * N
while layout(tempo)[0][2][1] > BEEP1 - 0.05 and tempo[0] < 1.15:      # hook must end before beep 1
    tempo[0] = tempo[1] = tempo[2] = round(tempo[0] + 0.005, 3)
while layout(tempo)[0][-1][1] > REEL_END - 0.25 and tempo[-1] < 1.12:   # gently tighten the last three lines
    for i in (N - 3, N - 2, N - 1): tempo[i] = round(tempo[i] + 0.005, 3)
out, beeps = layout(tempo)
T = tempo
# the hook can use its own tempo if it alone is tight
timing = {"tempo": T, "sms": [round(x, 3) for x in beeps],
          "lines": [{"start": round(st, 3), "end": round(en, 3), "src": [round(a, 3), round(b, 3)],
                     "segs": [[round(st + (segs[x][0] - a) / T[i], 3), round(st + (segs[x][1] - a) / T[i], 3)] for x in range(g[0], g[1])]}
                    for i, ((st, en, a, b), g) in enumerate(zip(out, groups))]}
json.dump(timing, open(os.path.join(BUILD, "vo_timing.json"), "w"), indent=1)
if "--report" in sys.argv:
    print(f"tempo {sorted(set(T))}  reel end {REEL_END}  beeps at {timing['sms']}")
    for i, (g, tm) in enumerate(zip(groups, timing["lines"])):
        print(f"{i+1:2d} segs {g[0]:2d}-{g[1]-1:2d}  src {tm['src'][0]:6.2f}-{tm['src'][1]:6.2f}  -> reel {tm['start']:6.2f}-{tm['end']:6.2f}  | {script[i]['roman'][:55]}")

# build the placed voice track
fc, ins = [], []
for i, tm in enumerate(timing["lines"]):
    a, b = tm["src"]
    fc.append(f"[0:a]atrim={max(0,a-0.04):.3f}:{b+0.08:.3f},asetpts=PTS-STARTPTS,atempo={T[i]},afade=t=in:d=0.02,"
              f"aresample=48000,adelay={int(tm['start']*1000)}:all=1[l{i}]")
fc.append("".join(f"[l{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0:duration=longest,apad,atrim=0:{REEL_END}[out]")
r = run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-filter_complex", ";".join(fc), "-map", "[out]", "-ac", "1", "-ar", "48000",
         os.path.join(BUILD, "vo_placed.wav")])
if r.returncode: print(r.stderr); sys.exit(1)
print("wrote build/vo_timing.json and build/vo_placed.wav")
