# Just Know It · "How a ₹10 scratch card really worked"

A 70-second, Netflix-documentary-style reel (1080×1920, 30 fps) built from two clips:

| Reel time | Source | What happens |
|---|---|---|
| 0–10 s | hook clip (natural speed) | scratch card → Nokia → "Recharge Successful". Kinetic hook text: *Remember this?* → *But how did it **actually** work?* The AI sparkle watermark is replaced by the Just Know It brain logo. |
| 10 s | — | red ribbon wipe + logo flash |
| 10–65.6 s | explainer (0–62.5 s, sped up 1.12×) | crimson/black documentary grade (teal grid → red), "EPISODE 01" lower third, red light sweep on every chapter, old @handle replaced by JUST KNOW IT |
| 65.6–70 s | end card | brain logo + wordmark, "Coin or nail? Tell me below 👇", **+ FOLLOW JUST KNOW IT** button |

Hinglish captions (word-by-word, current word in gold) follow the voiceover lines in `script.json`; the Nokia SMS beep plays at 8.3 s and 61.7 s.

Branding is on every frame: a brain + JUST KNOW IT bug in the top-left, plus the logo on the hook and the footer in the explainer. Film grain and vignette run throughout.

## Files
- `overlay.html`: all motion graphics on a transparent layer, with a deterministic `REEL.seek(t)` and the sound cues.
- `make_lut.py`: builds the `doc_red.cube` grade (cool hues become crimson, filmic contrast).
- `build.mjs`: grades and speeds up both clips, renders the overlay with Playwright, mixes the SFX and muxes the final MP4.
- `script.json`: the Hinglish voiceover lines and their timings (captions are built from it).
- `tools/align_vo.py`: splits the one-take voiceover at its pauses and matches the pieces to the script lines.
- `edit_short.json` + `tools/make_edit.py`: the ~49 s cut. The hook stays as is; voice at 1.25x with a few phrases dropped; each explainer scene is re-timed to last exactly as long as its line.
- `VOICEOVER.md` / `CAPTION.md`: ElevenLabs script and post captions.
- `assets/`: white and red brain marks, wordmark, and `nokia_sms.wav`.

## Render
```bash
cd reels/projects/justknowit-recharge
node build.mjs hook.mp4 explainer.mp4 --preview 1,4,6,20,57   # stills -> reels/output/justknowit-recharge-contact.jpg
node build.mjs hook.mp4 explainer.mp4                         # -> reels/output/justknowit-recharge.mp4
node build.mjs hook.mp4 explainer.mp4 --vo voiceover.mp3      # 71 s cut with voiceover (music ducks under it)
node build.mjs hook.mp4 explainer.mp4 --vo assets/voiceover_hinglish.mp3 --edit edit_short.json
                                                              # ~49 s cut -> reels/output/justknowit-recharge-short.mp4
```
Delete `build/base.mp4` after changing either source clip, so it gets rebuilt.
