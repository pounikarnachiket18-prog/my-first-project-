# Train comedy short (Blender)

Procedural Blender scene + compositor for a 16 s vertical (1080x1920, 30 fps) comedy short:
an electric loco and four coaches (General / AC / AC / General) hit a stray wagon, the
General-coach passengers spill out with their luggage, and the "planning officer" grins.

The narration track is **not** stored here; `compose.py` takes it from the reference video
you pass on the command line.

## Build and render

Needs a Python with `bpy` 5.x, numpy, scipy and pillow (`pip install bpy numpy scipy pillow`).

```bash
cd blender
python textures.py                        # liveries, ticket, plan board -> ../build/tex
python build.py                           # -> ../build/train_comedy.blend (~1.5 min)
python render.py ../build/train_comedy.blend ../build/frames --range 0 481 --skip-existing
cd ..
python ../../tools/sfx.py          # builds the shared SFX library once (reels/sfx)
python compose.py build/frames <reference.mp4> <out.mp4>
```

`render.py --frames 15,120,300 --pct 40 --samples 16` renders quick previews.
`compose.py --preview N` writes a contact sheet; `--no-sfx` leaves out the added impact sounds.

## Files

- `blender/spec.py` shared dimensions and palette
- `blender/textures.py` painted livery and prop textures (PIL)
- `blender/lib.py` material / mesh / keyframe helpers
- `blender/train.py` loco, coaches, bogies, freight wagon
- `blender/world.py` sky, terrain, track, catenary, trees, village, signals
- `blender/people.py` stylised characters with face rig, arm IK and per-frame baking
- `blender/props.py` luggage + toss physics, ticket, dust, debris, office set
- `blender/build.py` the shot list, animation and cameras (one camera per shot)
- `compose.py` grade, captions, fade and audio mux (ffmpeg)
