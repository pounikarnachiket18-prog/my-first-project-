"""Extend the near-square parchment background to a 1080x1920 (9:16) frame,
keeping both torn corners: top half goes to the top, bottom half to the bottom,
and plain parchment from the middle fills the gap with feathered seams."""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
im = Image.open(src).convert("RGB")
h = round(im.height * W / im.width)          # 1139
im = im.resize((W, h), Image.LANCZOS)
a = np.asarray(im).astype(np.float32)

half = h // 2
top, bot = a[:half], a[half:]
gap = H - top.shape[0] - bot.shape[0]
ov = 120                                       # feather overlap at each seam
# plain parchment band from the middle of the source, stretched to fill the gap
band_src = a[int(h * 0.28):int(h * 0.72)]
band = np.asarray(Image.fromarray(band_src.astype(np.uint8)).resize((W, gap + 2 * ov), Image.LANCZOS)).astype(np.float32)

out = np.zeros((H, W, 3), np.float32)
out[:half] = top
out[H - bot.shape[0]:] = bot
y0 = half - ov
ramp = np.linspace(0, 1, ov)[:, None, None]
for i in range(band.shape[0]):
    y = y0 + i
    if i < ov:                       # blend into top
        w = ramp[i]
        out[y] = out[y] * (1 - w) + band[i] * w
    elif i >= band.shape[0] - ov:    # blend into bottom
        w = ramp[band.shape[0] - 1 - i]
        out[y] = out[y] * (1 - w) + band[i] * w
    else:
        out[y] = band[i]
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(dst)
print("saved", dst)
