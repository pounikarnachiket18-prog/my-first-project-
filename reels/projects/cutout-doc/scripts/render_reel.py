"""Render a 10 s, 9:16 cutout-collage reel: six sticker cutouts land one by one
on the parchment background, each with its own entrance and idle motion.

usage: python3 scripts/render_reel.py <project_dir> <out.mp4>
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

proj, out = sys.argv[1], sys.argv[2]
W, H, FPS, DUR = 1080, 1920, 30, 10.0
N = int(FPS * DUR)
SIZE = 470  # cutout box size

def ease_out_cubic(x): return 1 - (1 - x) ** 3
def ease_out_back(x, s=1.9):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def ease_out_bounce(x):
    n, d = 7.5625, 2.75
    if x < 1 / d: return n * x * x
    if x < 2 / d: x -= 1.5 / d; return n * x * x + 0.75
    if x < 2.5 / d: x -= 2.25 / d; return n * x * x + 0.9375
    x -= 2.625 / d; return n * x * x + 0.984375
def clamp(x): return max(0.0, min(1.0, x))

bg_full = Image.open(f"{proj}/assets/background_9x16.png").convert("RGB")

def load(name):
    im = Image.open(f"{proj}/assets/{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox())
    im.thumbnail((SIZE, SIZE), Image.LANCZOS)
    return im

def shadow_of(im):
    a = im.getchannel("A").point(lambda v: int(v * 0.45))
    sh = Image.new("RGBA", im.size, (60, 35, 10, 0))
    sh.putalpha(a)
    pad = 30
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(sh, (pad, pad))
    return big.filter(ImageFilter.GaussianBlur(12)), pad

# name, centre, entrance start (s)
SPECS = [
    ("solar",   (285, 470),  0.25),
    ("bull",    (795, 470),  1.55),
    ("rocket",  (285, 1000), 2.85),
    ("ship",    (795, 1000), 4.15),
    ("phone",   (285, 1530), 5.45),
    ("ai_chip", (795, 1530), 6.75),
]
ENTER = 0.75
items = []
for name, c, t0 in SPECS:
    im = load(name)
    sh, pad = shadow_of(im)
    items.append(dict(name=name, c=c, t0=t0, im=im, sh=sh, pad=pad))

# extra effect layers
solar = items[0]["im"]
chip = items[5]["im"]
chip_glow = Image.new("RGBA", chip.size, (255, 190, 60, 0))
chip_glow.putalpha(chip.getchannel("A"))
gp = 40
chip_glow_big = Image.new("RGBA", (chip.width + 2 * gp, chip.height + 2 * gp), (0, 0, 0, 0))
chip_glow_big.paste(chip_glow, (gp, gp))
chip_glow_big = chip_glow_big.filter(ImageFilter.GaussianBlur(22))

def glint(im, p):
    """Diagonal light band sweeping across, masked to the cutout."""
    band = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(band)
    x = -im.width * 0.6 + p * im.width * 2.2
    d.polygon([(x, 0), (x + 70, 0), (x - im.height * 0.5 + 70, im.height), (x - im.height * 0.5, im.height)], fill=150)
    band = band.filter(ImageFilter.GaussianBlur(14))
    band = ImageChops.multiply(band, im.getchannel("A"))
    white = Image.new("RGBA", im.size, (255, 255, 240, 0))
    white.putalpha(band)
    return Image.alpha_composite(im, white)

# vignette
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = (1 - 0.32 * np.clip(r - 0.55, 0, 1) ** 1.4)[..., None]

def put(frame, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0, shadow=None, pad=0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        if shadow is not None:
            shadow = shadow.resize((max(1, int(shadow.width * scale)), max(1, int(shadow.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if shadow is not None:
            shadow = shadow.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    if shadow is not None:
        frame.alpha_composite(shadow, (int(cx - shadow.width / 2 + 10), int(cy - shadow.height / 2 + 16)))
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

ff = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
     "-movflags", "+faststart", out],
    stdin=subprocess.PIPE)

for f in range(N):
    t = f / FPS
    # slow camera push-in + drift on the paper
    z = 1.0 + 0.05 * (t / DUR)
    bw, bh = int(W * z), int(H * z)
    bg = bg_full.resize((bw, bh), Image.BILINEAR)
    ox = (bw - W) // 2 + int(8 * math.sin(t * 0.6))
    oy = (bh - H) // 2
    frame = bg.crop((ox, oy, ox + W, oy + H)).convert("RGBA")

    for it in items:
        lt = t - it["t0"]
        if lt < 0:
            continue
        p = clamp(lt / ENTER)
        cx, cy = it["c"]
        im, sh, pad = it["im"], it["sh"], it["pad"]
        n = it["name"]
        scale, rot, alpha = 1.0, 0.0, 1.0
        if n == "solar":                       # slide in from left, then glint
            cx = cx - (1 - ease_out_back(p, 1.3)) * 700
            rot = (1 - p) * 8
            g = (lt - ENTER) / 1.1
            if 0 <= g <= 1:
                im = glint(im, g)
            gi = ((lt - ENTER - 4.5) / 1.1)
            if 0 <= gi <= 1:
                im = glint(im, gi)
        elif n == "bull":                      # charge in from right with a lunge
            cx = cx + (1 - ease_out_back(p, 2.6)) * 750
            rot = -6 * math.sin(p * math.pi)
            if p >= 1:
                cy += -6 * abs(math.sin(lt * 4.0))   # snorting bob
        elif n == "rocket":                    # rise from below with engine shake
            cy = cy + (1 - ease_out_cubic(p)) * 1100
            cx += 3.5 * math.sin(lt * 61) * (1.0 if p < 1 else 0.45)
            cy += 2.5 * math.sin(lt * 47)
            if p >= 1:
                cy -= 10 * math.sin(lt * 1.6)
        elif n == "ship":                      # sail in from right, then bob on water
            cx = cx + (1 - ease_out_cubic(p)) * 760
            rot = 2.2 * math.sin(lt * 2.0)
            cy += 7 * math.sin(lt * 2.0 + 0.8)
        elif n == "phone":                     # pop up from bottom
            cy = cy + (1 - ease_out_back(p, 1.6)) * 600
            scale = 0.6 + 0.4 * ease_out_back(p, 1.6)
            if p >= 1:
                rot = 2 * math.sin(lt * 1.8)
        elif n == "ai_chip":                   # drop from top with bounce, then glow pulses
            cy = cy - (1 - ease_out_bounce(p)) * 900
            if p >= 1:
                pulse = 0.5 + 0.5 * math.sin((lt - ENTER) * 3.2)
                g = chip_glow_big.copy()
                g.putalpha(g.getchannel("A").point(lambda v: int(v * (0.35 + 0.65 * pulse))))
                frame.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
        alpha = clamp(lt / 0.12)
        put(frame, im, cx, cy, scale, rot, alpha, sh, pad)

    arr = np.asarray(frame.convert("RGB")).astype(np.float32) * vig
    # gentle global fade in/out
    fade = min(1.0, t / 0.3, (DUR - t) / 0.4)
    arr = arr * max(0.0, fade)
    ff.stdin.write(arr.clip(0, 255).astype(np.uint8).tobytes())

ff.stdin.close()
ff.wait()
print("rendered", out)
