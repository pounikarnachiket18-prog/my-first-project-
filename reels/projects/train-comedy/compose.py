#!/usr/bin/env python3
"""Final assembly: grade the Blender frames, burn animated Hinglish captions, fade out,
then mux with the ORIGINAL reference audio (unchanged) plus a very quiet SFX layer.

  python3 compose.py FRAMES_DIR REFERENCE_VIDEO OUT.mp4 [--no-sfx] [--preview N]
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Poppins-ExtraBold.ttf")
FPS = 30
N_FRAMES = 482
W, H = 1080, 1920
YELLOW = (255, 200, 61)
SAFFRON = (255, 140, 40)

# (word, start_seconds); a line ends where the next begins. '*' marks the keyword.
LINES = [
    [("Indian", 0.05), ("*train", 0.30), ("mein", 0.55)],
    [("general", 0.80), ("*dabba", 1.02), ("hamesha", 1.40)],
    [("sabse", 1.80), ("*aage", 2.02), ("ya", 2.50)],
    [("sabse", 2.80), ("*peeche", 2.98), ("hi", 3.40)],
    [("*kyun", 3.60), ("lagta", 3.80), ("hai?", 4.00)],
    [("Asli", 4.20), ("*reason", 4.48), ("ye", 4.95)],
    [("hai", 5.20), ("ki", 5.42), ("*railway", 5.52)],
    [("waale", 5.80), ("*sochte", 6.05), ("hain", 6.45)],
    [("agar", 6.80), ("*kabhi", 7.00), ("train", 7.25)],
    [("kahin", 7.40), ("*bhid", 7.60), ("gayi", 7.90)],
    [("toh", 8.20), ("*sabse", 8.35), ("pehle", 8.55)],
    [("wo", 8.80), ("log", 8.95), ("*lapete", 9.25)],
    [("jaaye", 9.80), ("jinka", 10.05), ("*ticket", 10.30)],
    [("sabse", 10.80), ("*sasta", 11.05), ("tha", 11.45)],
]
CAPTION_END = 12.9

# --- new original voiceover (our own script; see VOICEOVER.md) -------------------------
# (start_seconds, text); '*' marks the keyword. Word times are spread over each line and
# refined from the actual audio when the voiceover is supplied.
VO_SCRIPT = [
    (0.0, "Kabhi *notice kiya hai?"),
    (1.0, "Train mein *general dabba hamesha..."),
    (2.1, "...ya toh sabse *aage, ya sabse *peeche!"),
    (3.6, "Beech mein kabhi nahi. *Kyun?"),
    (5.2, "Kyunki railway ke *planning waale... bade *hoshiyaar hain."),
    (6.8, "Agar kabhi train kahin *bhid gayi..."),
    (8.8, "...toh sabse pehle *jhatka kisko lagega?"),
    (10.0, "*Sasta ticket waalon ko!"),
    (10.9, "Aur *AC waale? Beech mein... bilkul *safe."),
    (12.3, "Bas suitcase thoda... *exchange ho gaya."),
    (13.8, "*Planning ho toh aisi!"),
]
VO_CAPTION_END = 15.6
SFX_VO = [   # with our own narration the crash gap is ours: fuller effects bed
    (7.05, "whoosh_long", 0.55), (7.46, "boom", 1.0), (7.47, "hit", 0.9), (7.9, "hit", 0.35),
    (8.25, "whoosh_down", 0.4), (8.75, "swish", 0.35),
    (9.15, "pop_low", 0.3), (9.45, "pop_low", 0.28), (9.75, "pop_low", 0.3),
    (10.00, "pop_low", 0.25), (10.9, "pop_low", 0.28), (11.2, "pop_low", 0.3),
    (14.6, "ding", 0.35),
]


# --- the creator's own recording, one file, placed line by line on a retimed edit -------
# The recording runs ~24 s against a 16 s render, so the voice is sped up a little (pitch
# kept) and the edit is stretched to ~20 s with gentle slow-motion on the calmer shots.
REC_TEMPO = 1.25
REC_GAIN_DB = 11.5    # the recording is quiet (~-24 LUFS); bring it to ~-14 LUFS for Shorts
REC_LINES = [   # (rec_t0, rec_t1, out_t0, caption) -- '*' marks the keyword
    (0.08, 6.26, 0.10, "Indian *train mein general *dabba hamesha sabse *aage ya sabse *peeche hi kyun lagta hai?"),
    (7.17, 10.22, 5.20, "Asli *reason ye hai ki railway waale *sochte hain..."),
    (10.86, 13.30, 7.70, "Agar kabhi train kahin *bhid gayi..."),
    (13.70, 15.76, 10.50, "Toh sabse pehle wo log *pele jaayein,"),
    (15.80, 17.56, 12.20, "jinka ticket sabse *sasta tha!"),
    (17.88, 21.05, 14.55, "Bas... kisi ka *suitcase thoda badal gaya!"),
    (21.40, 23.78, 17.35, "*Planning ho toh aisi!"),
]
REC_IMPACT = 9.58   # end of "bhid gayi" in the edit
REC_EDIT = [    # (src_t0, src_t1, out_t0, out_t1) in seconds
    (0.0, 4.2, 0.0, 5.0),            # hero, general, aerial, window
    (4.2, 5.2, 5.0, 6.0),            # swoop
    (5.2, 6.8, 6.0, 8.75),           # planning office
    (6.8, 224 / 30, 8.75, REC_IMPACT),  # approach + drone dive to impact
    (224 / 30, 7.80, REC_IMPACT, 10.25),  # impact slow-motion
    (7.80, 8.8, 10.25, 11.15),       # rest of dive + orbit
    (8.8, 10.0, 11.15, 12.35),       # chaos
    (10.0, 10.8, 12.35, 13.45),      # ticket
    (10.8, 12.0, 13.45, 14.7),       # sasta: jumpers
    (12.0, 410 / 30, 14.7, 17.25),   # wrong suitcase
    (410 / 30, 482 / 30, 17.25, 20.2),  # babu
]
SFX_REC = [
    (REC_IMPACT - 0.42, "whoosh_long", 0.55), (REC_IMPACT, "boom", 1.0), (REC_IMPACT + 0.01, "hit", 0.9),
    (REC_IMPACT + 0.45, "hit", 0.35), (REC_IMPACT + 0.8, "whoosh_down", 0.4), (11.3, "swish", 0.35),
    (13.55, "pop_low", 0.3), (13.85, "pop_low", 0.28), (14.15, "pop_low", 0.3), (14.45, "pop_low", 0.25),
    (19.35, "ding", 0.3),
]


def rec_src_time(t):
    for s0, s1, o0, o1 in REC_EDIT:
        if o0 <= t < o1:
            return s0 + (t - o0) * (s1 - s0) / (o1 - o0)
    return REC_EDIT[-1][1] - 1e-3


def rec_out_spans():
    return [(o, o + (r1 - r0) / REC_TEMPO) for (r0, r1, o, _) in REC_LINES]


def build_rec_vo(tmp, path, dur):
    out = os.path.join(tmp, "vo.wav")
    parts = []
    for i, (r0, r1, o, _) in enumerate(REC_LINES):
        ms = int(o * 1000)
        parts.append("[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,aresample=44100,rubberband=tempo=%.3f,"
                     "afade=t=in:d=0.01,afade=t=out:st=%.3f:d=0.04,aformat=channel_layouts=stereo,"
                     "adelay=%d|%d[v%d]" % (r0, r1, REC_TEMPO, (r1 - r0) / REC_TEMPO - 0.05, ms, ms, i))
    fc = "[0:a]asplit=%d%s;" % (len(parts), "".join("[x%d]" % i for i in range(len(parts))))
    fc += ";".join(p.replace("[0:a]", "[x%d]" % i, 1) for i, p in enumerate(parts))
    fc += ";" + "".join("[v%d]" % i for i in range(len(parts))) + \
        "amix=inputs=%d:normalize=0:duration=longest,apad=whole_dur=%.3f[a]" % (len(parts), dur)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-filter_complex", fc, "-map", "[a]",
                    "-ar", "44100", out], check=True)
    return out


def lines_from_script(script, spans=None, end=VO_CAPTION_END):
    """Caption chunks (max ~4 words) with word times spread by length over each line."""
    out = []
    for i, (t0, text) in enumerate(script):
        t1 = script[i + 1][0] if i + 1 < len(script) else end
        if spans and i < len(spans) and spans[i]:
            t0, t1 = spans[i]
        words = [w for w in text.replace("...", " ").split() if w]
        total = sum(len(w.strip("*")) + 2 for w in words)
        span = (t1 - t0) * 0.92
        t = t0
        chunk = []
        for w in words:
            chunk.append((w, round(t, 3)))
            t += span * (len(w.strip("*")) + 2) / total
            if len(chunk) == 4 or w.endswith(("?", "!", ".", ",")):
                out.append(chunk)
                chunk = []
        if chunk:
            out.append(chunk)
    return out
FADE_START, FADE_END = 462, 481

# quiet supplementary SFX (seconds, name, gain) — under the original audio, never replacing it
SFX = [
    (7.46, "boom", 0.22), (7.47, "hit", 0.16),
    (9.15, "pop_low", 0.08), (9.45, "pop_low", 0.07), (9.75, "pop_low", 0.08),
    (10.00, "pop_low", 0.06), (10.9, "pop_low", 0.07),
]


SPOKEN = []


def line_at(t):
    for i, ln in enumerate(LINES):
        start = ln[0][1]
        end = LINES[i + 1][0][1] if i + 1 < len(LINES) else CAPTION_END
        end = min(end, start + 2.2)
        for (s0, s1) in SPOKEN:              # rec mode: clear the caption once the line is said
            if s0 - 0.05 <= start < s1:
                end = min(end, s1 + 0.25)
        if start <= t < end:
            return i, ln, start, end
    return None


def ease_out_back(x):
    c1, c3 = 1.70158, 2.70158
    x = min(1.0, max(0.0, x))
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


FONTS = {}


def font(size):
    size = int(size)
    if size not in FONTS:
        FONTS[size] = ImageFont.truetype(FONT, size)
    return FONTS[size]


def draw_caption(img, t):
    hit = line_at(t)
    if not hit:
        return img
    i, ln, start, end = hit
    base = 92
    pop = ease_out_back((t - start) / 0.18)
    alpha = min(1.0, (end - t) / 0.12) if t > end - 0.12 and i == len(LINES) - 1 else 1.0
    words = []
    for k, (w, ws) in enumerate(ln):
        we = ln[k + 1][1] if k + 1 < len(ln) else end
        key = w.startswith("*")
        txt = w.lstrip("*")
        active = ws <= t < we
        spoken = t >= ws
        wp = ease_out_back((t - ws) / 0.14) if spoken else 0.0
        size = base * (1.0 + (0.12 * wp if active else 0.0))
        col = YELLOW if key else (255, 255, 255)
        if not spoken:
            col = tuple(int(c * 0.82) for c in col)
        words.append((txt, size, col, active))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    gap = 22
    # fit long chunks inside the frame (measured at rest size so it doesn't pulse)
    rest = sum(d.textlength(w, font=font(base)) for (w, _, _, _) in words) + gap * (len(words) - 1)
    k = min(1.0, (W - 150) / rest)
    if k < 1.0:
        words = [(w, sz * k, c, a) for (w, sz, c, a) in words]
        gap = gap * k
    widths = [d.textlength(w, font=font(sz)) for (w, sz, _, _) in words]
    total = sum(widths) + gap * (len(words) - 1)
    x = (W - total) / 2
    y = 1395
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    for (w, sz, col, act), wd in zip(words, widths):
        f = font(sz)
        ds.text((x + 4, y + 10), w, font=f, fill=(0, 0, 0, 170), anchor="ls")
        d.text((x, y), w, font=f, fill=col + (255,), anchor="ls", stroke_width=7,
               stroke_fill=(15, 12, 10, 255))
        x += wd + gap
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    comp = Image.alpha_composite(shadow, layer)
    # line pop-in: scale from 82% -> 100% around caption centre
    s = 0.82 + 0.18 * pop
    if abs(s - 1) > 1e-3:
        cw, ch = int(W * s), int(H * s)
        comp = comp.resize((cw, ch), Image.BICUBIC)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cy = 1365
        canvas.paste(comp, (int((W - cw) / 2), int(cy - cy * s)), comp)
        comp = canvas
    if alpha < 1:
        a = comp.split()[3].point(lambda v: int(v * alpha))
        comp.putalpha(a)
    return Image.alpha_composite(img.convert("RGBA"), comp).convert("RGB")


IMPACT_F = 224


def _bloom(x):
    lum = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    hi = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * x
    im = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8))
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    b1 = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR),
                    dtype=np.float32) / 255.0
    b2 = np.asarray(small.filter(ImageFilter.GaussianBlur(22)).resize((W, H), Image.BILINEAR),
                    dtype=np.float32) / 255.0
    return b1 * 0.35 + b2 * 0.4


def grade(arr, f, seed=None):
    """Cinematic golden-hour grade: bloom, teal shadows / amber highlights, S-curve,
    a touch more saturation, vignette, grain, and a flash on the impact frames."""
    x = arr.astype(np.float32) / 255.0
    x = x + _bloom(x) * np.array([1.0, 0.85, 0.65])
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    shadows = np.clip(1 - lum * 2.2, 0, 1)
    highs = np.clip((lum - 0.5) * 2.0, 0, 1)
    x = x + shadows * np.array([-0.022, 0.004, 0.03]) + highs * np.array([0.03, 0.012, -0.03])
    x = np.clip(x, 0, 1)
    x = x + 0.10 * (x - 0.5) * (1 - np.abs(2 * x - 1))
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = lum + (x - lum) * 1.1
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    vig = 1 - 0.32 * np.clip(r - 0.5, 0, 1) ** 1.5
    x = x * vig[..., None]
    if IMPACT_F <= f < IMPACT_F + 4:
        k = [0.55, 0.3, 0.12, 0.04][f - IMPACT_F]
        x = x + k * (np.array([1.0, 0.9, 0.75]) - x)
    rng = np.random.default_rng(f if seed is None else seed)
    x = x + rng.normal(0, 0.008, x.shape[:2])[..., None]
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def frame_image(frames_dir, f):
    p = os.path.join(frames_dir, "f%04d.png" % f)
    if not os.path.exists(p):
        # fall back to nearest rendered frame (lets partial renders preview)
        cands = sorted(int(n[1:5]) for n in os.listdir(frames_dir) if n.startswith("f"))
        near = min(cands, key=lambda c: abs(c - f))
        p = os.path.join(frames_dir, "f%04d.png" % near)
    im = Image.open(p).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    return im


def build_sfx(tmp, ref_audio_dur=N_FRAMES / FPS):
    cues = [{"t": t, "sfx": n, "gain": g, "pan": 0} for (t, n, g) in SFX]
    cp = os.path.join(tmp, "cues.json")
    with open(cp, "w") as fh:
        json.dump(cues, fh)
    out = os.path.join(tmp, "sfx.wav")
    tools = os.path.join(HERE, "..", "..", "tools", "sfx.py")
    subprocess.run([sys.executable, tools, "mix", cp, out, str(ref_audio_dur)], check=True)
    return out


TAG = False


def _clips(path):
    if os.path.isdir(path):
        fs = sorted(f for f in os.listdir(path) if f.split(".")[0].isdigit())
        return [os.path.join(path, f) for f in fs]
    return None


def _dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                        "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def vo_spans(path):
    """(start, end) of each script line in the supplied voiceover."""
    clips = _clips(path)
    if clips:
        return [(VO_SCRIPT[i][0], VO_SCRIPT[i][0] + _dur(c)) for i, c in enumerate(clips[:len(VO_SCRIPT)])]
    # one file: find speech segments by energy, then match them to lines in order
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le",
                        "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    hop = 160
    e = np.sqrt(np.convolve(x ** 2, np.ones(400) / 400, "same")[::hop] + 1e-9)
    on = e > max(0.02, np.percentile(e, 90) * 0.12)
    segs, st = [], None
    for i, v in enumerate(on):
        t = i * hop / 16000
        if v and st is None:
            st = t
        if not v and st is not None:
            segs.append([st, t]); st = None
    if st is not None:
        segs.append([st, len(on) * hop / 16000])
    merged = []
    for sgm in segs:                        # merge gaps shorter than 0.28 s (within a line)
        if merged and sgm[0] - merged[-1][1] < 0.28:
            merged[-1][1] = sgm[1]
        elif sgm[1] - sgm[0] > 0.08:
            merged.append(sgm)
    if len(merged) == len(VO_SCRIPT):
        return [tuple(m) for m in merged]
    print("vo_spans: %d segments for %d lines; using script times" % (len(merged), len(VO_SCRIPT)))
    return None


def build_vo(tmp, path, dur):
    clips = _clips(path)
    out = os.path.join(tmp, "vo.wav")
    if not clips:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "2", "-ar", "44100", out],
                       check=True)
        return out
    cmd = ["ffmpeg", "-v", "error", "-y"]
    parts = []
    for i, c in enumerate(clips[:len(VO_SCRIPT)]):
        cmd += ["-i", c]
        ms = int(VO_SCRIPT[i][0] * 1000)
        parts.append("[%d:a]aresample=44100,aformat=channel_layouts=stereo,adelay=%d|%d[v%d]" %
                     (i, ms, ms, i))
    fc = ";".join(parts) + ";" + "".join("[v%d]" % i for i in range(len(parts))) + \
        "amix=inputs=%d:normalize=0:duration=longest,apad=whole_dur=%.3f[a]" % (len(parts), dur)
    cmd += ["-filter_complex", fc, "-map", "[a]", out]
    subprocess.run(cmd, check=True)
    return out


def draw_tag(im):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 34)
    txt = "JUST FOR FUN"
    x0, y0 = W - 60, 150
    bb = d.textbbox((x0, y0), txt, font=f, anchor="rm")
    d.rounded_rectangle([bb[0] - 22, bb[1] - 12, bb[2] + 22, bb[3] + 12], 26, fill=(0, 0, 0, 120))
    d.text((x0, y0), txt, font=f, fill=(255, 255, 255), anchor="rm")
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("reference", help="reference video (original audio) or, with --vo, the "
                    "new voiceover: one audio file or a folder of per-line clips 01..11")
    ap.add_argument("out")
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--vo", action="store_true", help="use our own voiceover + new captions")
    ap.add_argument("--rec", action="store_true", help="the creator's single-file recording, "
                    "placed per REC_LINES on the retimed REC_EDIT")
    ap.add_argument("--preview", type=int, default=0, help="only write a contact sheet of N frames")
    a = ap.parse_args()
    global LINES, CAPTION_END, SFX, TAG
    if a.vo:
        spans = vo_spans(a.reference)
        LINES = lines_from_script(VO_SCRIPT, spans)
        CAPTION_END = VO_CAPTION_END
        SFX = SFX_VO
        TAG = True
    if a.rec:
        return main_rec(a)
    if a.preview:
        picks = np.linspace(0, N_FRAMES - 1, a.preview).astype(int)
        tiles = []
        for f in picks:
            im = draw_caption(Image.fromarray(grade(np.asarray(frame_image(a.frames, f)), f)), f / FPS)
            tiles.append(im.resize((270, 480)))
        cols = 8
        rows = math.ceil(len(tiles) / cols)
        sheet = Image.new("RGB", (cols * 270, rows * 480))
        for k, t in enumerate(tiles):
            sheet.paste(t, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(a.out)
        print("sheet ->", a.out)
        return
    tmp = tempfile.mkdtemp(prefix="trainc_")
    vid = os.path.join(tmp, "video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                            "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", vid],
                           stdin=subprocess.PIPE)
    for f in range(N_FRAMES):
        im = frame_image(a.frames, f)
        arr = grade(np.asarray(im), f)
        im = draw_caption(Image.fromarray(arr), f / FPS)
        if TAG:
            im = draw_tag(im)
        if f >= FADE_START:
            k = 1 - (f - FADE_START) / (FADE_END - FADE_START)
            im = Image.fromarray((np.asarray(im).astype(np.float32) * max(0, k)).astype(np.uint8))
        enc.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    dur = N_FRAMES / FPS
    if a.vo:
        vo = build_vo(tmp, a.reference, dur)
        sfx = build_sfx(tmp, dur)
        af = ("[1:a]aresample=44100,apad=whole_dur=%.3f,asplit=2[o][ok];[2:a]aresample=44100,volume=0.32[s];"
              "[s][ok]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=250[sd];"
              "[o][sd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" % dur)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", vo, "-i", sfx,
               "-filter_complex", af, "-map", "0:v", "-map", "[a]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "44100", "-t", "%.3f" % dur,
               "-movflags", "+faststart", a.out]
        subprocess.run(cmd, check=True)
        print("wrote", a.out)
        return
    # original audio track, untouched, padded with silence to the video length
    if a.no_sfx:
        af = "[1:a]apad=whole_dur=%.3f[a]" % dur
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", a.reference, "-filter_complex", af,
               "-map", "0:v", "-map", "[a]"]
    else:
        sfx = build_sfx(tmp, dur)
        af = ("[1:a]apad=whole_dur=%.3f[o];[2:a]aresample=44100,volume=0.2[s];"
              "[o][s]amix=inputs=2:duration=first:normalize=0[a]" % dur)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", a.reference, "-i", sfx,
               "-filter_complex", af, "-map", "0:v", "-map", "[a]"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "44100", "-t", "%.3f" % dur,
            "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("wrote", a.out)


def main_rec(a):
    global LINES, CAPTION_END, SPOKEN
    spans = rec_out_spans()
    SPOKEN = spans
    LINES = lines_from_script([(o, txt) for (_, _, o, txt) in REC_LINES], spans)
    CAPTION_END = spans[-1][1] + 0.3
    dur = REC_EDIT[-1][3]
    n_out = int(round(dur * FPS))
    cache = {}

    def src(f):
        f = max(0, min(N_FRAMES - 1, f))
        if f not in cache:
            if len(cache) > 6:
                cache.pop(min(cache))
            cache[f] = np.asarray(frame_image(a.frames, f), dtype=np.float32)
        return cache[f]

    def out_frame(n):
        t = n / FPS
        sf = rec_src_time(t) * FPS
        f0 = int(math.floor(sf))
        w = sf - f0
        arr = src(f0) if w < 0.04 else (src(f0 + 1) if w > 0.96 else src(f0) * (1 - w) + src(f0 + 1) * w)
        im = Image.fromarray(grade(arr.astype(np.uint8), f0, seed=n))
        im = draw_tag(draw_caption(im, t))
        if f0 >= FADE_START:
            k = 1 - (sf - FADE_START) / (FADE_END - FADE_START)
            im = Image.fromarray((np.asarray(im).astype(np.float32) * max(0, k)).astype(np.uint8))
        return im

    if a.preview:
        tiles = [out_frame(int(n)).resize((270, 480)) for n in np.linspace(0, n_out - 1, a.preview)]
        cols = 8
        sheet = Image.new("RGB", (cols * 270, math.ceil(len(tiles) / cols) * 480))
        for k, tl in enumerate(tiles):
            sheet.paste(tl, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(a.out)
        print("sheet ->", a.out)
        return
    tmp = tempfile.mkdtemp(prefix="trainc_")
    vid = os.path.join(tmp, "video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                            "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", vid],
                           stdin=subprocess.PIPE)
    for n in range(n_out):
        enc.stdin.write(np.asarray(out_frame(n), dtype=np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    global SFX
    SFX = SFX_REC
    vo = build_rec_vo(tmp, a.reference, dur)
    sfx = build_sfx(tmp, dur)
    af = ("[1:a]aresample=44100,volume=%.1fdB,apad=whole_dur=%.3f,asplit=2[o][ok];"
          "[2:a]aresample=44100,volume=0.32[s];"
          "[s][ok]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=250[sd];"
          "[o][sd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" % (REC_GAIN_DB, dur))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", vo, "-i", sfx, "-filter_complex", af,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "44100", "-t", "%.3f" % dur, "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
