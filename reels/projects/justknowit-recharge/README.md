# Just Know It · "How a ₹10 scratch card really worked"

A 60-second, Netflix-documentary-style reel (1080×1920, 30 fps) built from two clips:

| Reel time | Source | What happens |
|---|---|---|
| 0–6 s | hook clip (10 s, sped up 1.67×) | scratch card → Nokia → "Recharge Successful". Kinetic hook text: *Remember this?* → *But how did it **actually** work?* The AI sparkle watermark is replaced by the Just Know It brain logo. |
| 6 s | — | red ribbon wipe + logo flash |
| 6–55.6 s | explainer (0–62.5 s, sped up 1.26×) | crimson/black documentary grade (teal grid → red), "EPISODE 01" lower third, red light sweep on every chapter, old @handle replaced by JUST KNOW IT |
| 55.6–60 s | end card | brain logo + wordmark, "Coin or nail? Tell me below 👇", **+ FOLLOW JUST KNOW IT** button |

Branding is on every frame: a brain + JUST KNOW IT bug in the top-left, plus the logo on the hook and the footer in the explainer. Film grain and vignette run throughout.

## Files
- `overlay.html`: all motion graphics on a transparent layer, with a deterministic `REEL.seek(t)` and the sound cues.
- `make_lut.py`: builds the `doc_red.cube` grade (cool hues become crimson, filmic contrast).
- `build.mjs`: grades and speeds up both clips, renders the overlay with Playwright, mixes the SFX and muxes the final MP4.
- `assets/`: white and red brain marks and the wordmark, cut from `logo_source.png`.

## Render
```bash
cd reels/projects/justknowit-recharge
node build.mjs hook.mp4 explainer.mp4 --preview 1,4,6,20,57   # stills -> reels/output/justknowit-recharge-contact.jpg
node build.mjs hook.mp4 explainer.mp4                         # -> reels/output/justknowit-recharge.mp4
```
Delete `build/base.mp4` after changing either source clip, so it gets rebuilt.
