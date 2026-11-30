# Recharge Card Documentary (upgraded): Blender + Remotion

**Output (current, 16:9):** `reels/output/recharge-doc-16x9.mp4`. 1920×1080, 30 fps, 71 s, AAC audio.
Earlier vertical (1080×1920) cuts are kept as `reels/output/recharge-doc-70s.mp4` (70 s) and `recharge-doc.mp4` (91 s). The vertical edit's code is in git history (commit 68389c6).

**16:9 version:** the Blender shots are re-rendered in widescreen (`RECHARGE_WIDE=1` gives 960×540 fast renders into `renders_wide/`, with per-shot lens reframing in `WIDE_LENS`). The edit is laid out for 1920×1080. The recharge split screen is phone left / network right. The hook is the user's own 16:9 clip (`assets/hook/hook16x9_source.mp4`), played full-frame. Its quiet native audio is kept and topped with the reel's sound design: scratch, key tones in time with the taps, processing blips and a success chime.

**Hook:** the user's own 10 s clip (`assets/hook/hook_source.mp4`, not in git) is played clean with its own audio: a ₹10 card is scratched, then `*121*PIN#` is dialled on a Nokia 3310, then "Recharge Successful". It cuts straight into the explanation; the earlier Blender scratch hook (`s01a`, `s01b`) is no longer in the edit.
**Meme sounds:** ten user-supplied clips plus an "alag hi level" ending (`assets/sfx/memes`, not in git) are placed on story beats in `audio.py`, with the music and effects ducked under them.

The rest of the edit uses the Blender plates:
- **Speed camera:** speed ramps that remap the plates in time, 2D punch-ins, crash zooms and drifts with speed-driven motion blur and speed lines, and whip-pan transitions with a light streak and a whoosh and hit on every cut. The guillotine and success moments get an impact shake.
- **Motion graphics:** slam-in numbered chapter titles, kinetic captions with amber highlight slabs, and a viewfinder HUD on the system scenes. Also signal rings, a burst and "DONE" stamp, and a "1 NEW MESSAGE" chip.
- **Sound:** a new 70 s score. The SMS arrival plays the user-supplied Nokia message tone (`assets/sfx/nokia_sms.wav`, cut from the uploaded MP3 and not in git); without it an original chime is used.
The original version is kept unchanged in `projects/recharge-3d/` (`output/recharge-3d.mp4`).

Story order follows the approved brief. The Hinglish narration appears on screen as kinetic captions; for the 70 s cut it is condensed (184 words, max 3.9 words/s), and its timing is in `timeline.py`.

| # | Scene | 3D shots (Blender) | Motion graphics (Remotion) |
|---|---|---|---|
| 1 | Hook | the user's clip (scratch → dial → Recharge Successful). The Blender hook `s01a`/`s01b` is kept in `scenes.py` but no longer used | none, played clean |
| 2 | Birth of the PIN | `s02a` dolly down a server aisle · `s02b` orbit as the PIN assembles | PIN generator (duplicate rejected, unique accepted), UNUSED record, 10¹⁶ counter |
| 3 | Printed & hidden | `s03a–d` press line: PIN printer → silver coating → guillotine stack · `s03e` exploded layers | 4-step process tracker, numbered layer legend |
| 4 | Journey | `s04a` isometric India map, one hero card · `s04b` neighbourhood recharge shop, card handed over | Labels that follow the camera, INACTIVE→ACTIVE explainer ("in some systems") |
| 5 | Recharge | `s05a` Nokia dialling `*1XX*PIN#` (top) · `s05b` network model (bottom) | Request payload, 4-point verification checklist, "illustrative" tag |
| 6 | Talktime & data | `s06a` coins and data cubes fill glass vessels (rigid-body physics) · `s06b` LCD close-up | Live ₹ / MB counters, success bloom |
| 7 | Then & now | `s07a` antique desk: Nokia + scratched card + coin, then an iPhone showing a UPI recharge | THEN/NOW tags, end card |

## Pipeline

```bash
cd reels/projects/recharge-doc
node textures/make.mjs                      # card faces, scratch/mask sequences, coin relief, sheets, boards, screens
cd blender && RECHARGE_WIDE=1 python scenes.py s02a   # one shot per call (s02a ... s07a), resumable -> renders_wide/<shot>/
cd .. && python3 timeline.py                # scenes, captions, speed ramps, camera moves, events -> timeline.json
python3 audio.py                            # sound design + score -> remotion/public/audio/mix.wav
cd remotion && node syncmeta.mjs && node proxy.mjs --final
npx remotion render src/index.ts RechargeDoc out/recharge-doc-16x9.mp4 --browser-executable=<chrome-headless-shell>
```

- `blender/scenes.py` builds every set procedurally and loads the user-supplied models.
- Fast mode (`FAST = True`) renders at 540×960 with ≤7 samples, and 24 fps shots on alternate frames.
- `remotion/src/Doc.tsx` and `ui.tsx` hold the edit, captions and per-scene graphics. `npm run studio` previews it.

## User-supplied 3D models (not in git: no licence file was included; please check each source)
`assets/nokia-6230` (FBX) · `assets/iphone-12` (OBJ) · `assets/antique-desk` (USDZ, Sketchfab) · `assets/server-rack` (Collada → glTF) · `assets/server-racking-system` (FBX) · `assets/radio-tower` (FBX) · `assets/hand` (OBJ).
Not used: a Chinese feng-shui coin (CC-BY 3.0, Artec 3D), because the brief asks for an Indian coin, and a sci-fi supercomputer, because the brief rules out generic futuristic looks.

## Accuracy notes
All PINs are fictional. `*1XX*` stands in for operator short codes. The network and server views are labelled illustrative. Activation-before-sale is described as "in some systems". Shop rates and the talktime split are marked illustrative.
