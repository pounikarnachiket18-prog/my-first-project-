"""Render frames from the built .blend.

  python render.py BLEND OUTDIR --frames 0,30,60   [--pct 50] [--samples 16]
  python render.py BLEND OUTDIR --range 0 481      [--pct 100] [--samples 40] [--skip-existing]
"""
import argparse
import os
import sys
import time

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("blend")
ap.add_argument("outdir")
ap.add_argument("--frames", default=None)
ap.add_argument("--range", nargs=2, type=int, default=None)
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=None)
ap.add_argument("--skip-existing", action="store_true")
ap.add_argument("--no-blur", action="store_true")
args = ap.parse_args(sys.argv[1:])

bpy.ops.wm.open_mainfile(filepath=args.blend)
sc = bpy.context.scene
sc.render.resolution_percentage = args.pct
if args.samples:
    sc.cycles.samples = args.samples
if args.no_blur:
    sc.render.use_motion_blur = False
os.makedirs(args.outdir, exist_ok=True)
if args.frames:
    frames = [int(x) for x in args.frames.split(",")]
else:
    frames = list(range(args.range[0], args.range[1] + 1, args.step))
for f in frames:
    out = os.path.join(args.outdir, "f%04d.png" % f)
    if args.skip_existing and os.path.exists(out):
        continue
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("FRAME %d %.1fs" % (f, time.time() - t), flush=True)
