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
FADE_START, FADE_END = 462, 481

# quiet supplementary SFX (seconds, name, gain) — under the original audio, never replacing it
SFX = [
    (7.46, "boom", 0.22), (7.47, "hit", 0.16),
    (9.15, "pop_low", 0.08), (9.45, "pop_low", 0.07), (9.75, "pop_low", 0.08),
    (10.00, "pop_low", 0.06), (10.9, "pop_low", 0.07),
]


def line_at(t):
    for i, ln in enumerate(LINES):
        start = ln[0][1]
        end = LINES[i + 1][0][1] if i + 1 < len(LINES) else CAPTION_END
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


def grade(arr, f):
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
    rng = np.random.default_rng(f)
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


def build_sfx(tmp, ref_audio_dur):
    cues = [{"t": t, "sfx": n, "gain": g, "pan": 0} for (t, n, g) in SFX]
    cp = os.path.join(tmp, "cues.json")
    with open(cp, "w") as fh:
        json.dump(cues, fh)
    out = os.path.join(tmp, "sfx.wav")
    tools = os.path.join(HERE, "..", "..", "tools", "sfx.py")
    subprocess.run([sys.executable, tools, "mix", cp, out, str(N_FRAMES / FPS)], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("reference")
    ap.add_argument("out")
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--preview", type=int, default=0, help="only write a contact sheet of N frames")
    a = ap.parse_args()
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
                            "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", vid],
                           stdin=subprocess.PIPE)
    for f in range(N_FRAMES):
        im = frame_image(a.frames, f)
        arr = grade(np.asarray(im), f)
        im = draw_caption(Image.fromarray(arr), f / FPS)
        if f >= FADE_START:
            k = 1 - (f - FADE_START) / (FADE_END - FADE_START)
            im = Image.fromarray((np.asarray(im).astype(np.float32) * max(0, k)).astype(np.uint8))
        enc.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    dur = N_FRAMES / FPS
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


if __name__ == "__main__":
    main()
