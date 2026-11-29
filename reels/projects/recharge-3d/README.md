# How a ₹10 Scratch Card Worked: Blender reel (65 s)

A 3D explainer reel (1080×1920, 30 fps). The hook recreates the classic recharge moment in Blender. The explainer then follows the 16-digit PIN through the whole system. See `SCRIPT.md` for the script.

| Time | Part | 3D shot (Blender) | Overlay (HTML/GSAP) |
|---|---|---|---|
| 0:00 | Hook: desk | `h1` dolly-in on the sealed card | "INDIA · 2008" lower third |
| 0:02.5 | Hook: scratch | `h2` macro: coin scratches, flakes fly, PIN appears | (none) |
| 0:06.5 | Hook: rack focus | `h3` card to phone | (none) |
| 0:08 | Hook: phone | `phone` keys press, PIN types, wait, ✓ success | (none) |
| 0:13 | Hook: rise | `h6` top-down, then a wipe to the `blueprint` pass | "But how did 16 digits…" |
| 0:15 | Title | `blueprint` still | Title card |
| 0:18 | 01 Born in a computer | `servers` corridor | PIN roller, database rows, combination counter |
| 0:24 | 02 Printed & hidden | `layers` exploded card | Numbered layer badges and legend |
| 0:30 | 03 Switched on in transit | `route` diorama, box changes red → green | Pinned labels, INACTIVE → ACTIVE chip |
| 0:36 | 04 The dial | `network` packet: phone → tower → switch → USSD → operator | `*120*PIN#` breakdown, pinned labels |
| 0:43 | 05 The check | `servers_close` | Checklist, balance counter, USED stamp |
| 0:50 | 06 Talktime or data | `wallets` cards drop into two glowing jars | Labels, where-did-₹10-go bar |
| 0:56 | 07 The reply | `phone` (wait → success) | Round-trip timer, SMS bubble |
| 1:00.5 | Outro | `outro` warm desk | Closing lines, CTA |

## Build

Everything is generated: textures, 3D models, sound effects and music. No downloaded assets are used.

```bash
cd reels
pip install bpy==5.3.0                                # Blender as a Python module (needs Python 3.13)
node projects/recharge-3d/textures/make.mjs           # card faces, scratch sequence, phone screens
cd projects/recharge-3d/blender
python build.py all                                   # renders every shot to ../renders/ (CPU Cycles, about 1.5 h)
python build.py h2 --preview --still 30               # quick low-res check of one frame
cd ../../..
node projects/recharge-3d/meta.mjs                    # bundles camera projections for the pinned labels
node tools/render.mjs projects/recharge-3d            # composite + sound -> output/recharge-3d.mp4
```

Notes:
- The 3D renders at 720×1280 and 15 fps to keep CPU render time practical. The compositor scales the frames up and adds slow 2D pushes, and all text is drawn at full 1080p.
- `build.py` writes each shot's camera projection of key 3D points to `renders/<shot>.json`, so the labels stay pinned to the objects.
- Music (`score_recharge3d`) and every sound effect are synthesized in `tools/sfx.py`.
