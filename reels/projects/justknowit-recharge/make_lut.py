"""Build the 'Netflix documentary' grade as a 3D LUT (.cube).
Cool hues (cyan/teal/blue) are rotated to deep crimson; warm hues (gold text, wood, the
red card) stay. Then a filmic curve crushes blacks and softens highlights."""
import sys, colorsys
import numpy as np
N = 33
out = sys.argv[1] if len(sys.argv) > 1 else "build/doc_red.cube"
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
lines = [f"LUT_3D_SIZE {N}"]
for bi in range(N):
    pass
vals = np.linspace(0, 1, N)
rows = []
for b in vals:
    for g in vals:
        for r in vals:
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            deg = h * 360
            # weight: 1 inside 168..255 deg (cyan..blue), feathered edges
            w = smooth(deg, 150, 172) * (1 - smooth(deg, 250, 275))
            target = 352.0  # crimson
            nh = ((deg + w * ((target - deg) % 360)) % 360) / 360 if w > 0 else h
            ns = s * (1 + 0.35 * w)            # a touch richer red
            nv = v * (1 - 0.12 * w)            # and a little darker
            ns = min(ns, 1.0)
            # gentle global desaturation for a documentary feel
            ns *= 0.9
            R, G, B = colorsys.hsv_to_rgb(nh, ns, nv)
            # filmic curve: crush blacks, keep mids, roll highlights
            def curve(x):
                x = max(0.0, x - 0.025) / 0.975
                return 1 / (1 + np.exp(-6.2 * (x - 0.5))) * 1.0
            c0, c1 = curve(0), curve(1)
            R, G, B = [(curve(x) - c0) / (c1 - c0) for x in (R, G, B)]
            # warm the highlights very slightly, cool-neutral shadows
            L = 0.2126 * R + 0.7152 * G + 0.0722 * B
            R = R + 0.025 * L; B = B - 0.02 * L
            rows.append(f"{min(max(R,0),1):.6f} {min(max(G,0),1):.6f} {min(max(B,0),1):.6f}")
open(out, "w").write("\n".join(lines + rows) + "\n")
print("wrote", out)
