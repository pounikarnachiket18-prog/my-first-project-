# Just Know It · "How a ₹10 scratch card really worked" (16:9 documentary)

**Output (current):** `reels/output/justknowit-recharge-16x9.mp4`. 1920×1080, 30 fps, 71 s, Hinglish voiceover, AAC.
This is the 16:9 version of the 9:16 Just Know It reel (branch `claude/new-session-0hmvqs`, `reels/projects/justknowit-recharge`). It uses the same branding, documentary look and voiceover, built on this project's 3D plates.
- **Voiceover:** `vo/voiceover_hinglish.mp3` (the same one-take Hinglish voice), placed by `vo/tools/align_vo.py` with the first Nokia beep moved to 7.65 s for this hook. It is the master clock. `timeline.py` lays every scene, plate and graphic on its phrases, and the captions are the voiceover lines, word by word with the current word in gold.
- **Look:**
  - The hook carries "Remember this?" and "But how did it *actually* work?" with a DOCUMENTARY tag; the brain logo replaces the clip's AI ✦ watermark.
  - A red ribbon wipe with a logo flash leads to the EPISODE 01 lower third and the title card "How a ₹10 scratch card really worked".
  - STEP 01–07 serif headings each get a red light sweep. A crimson documentary grade, grain and vignette run throughout.
  - A JUST KNOW IT bug and footer appear on every frame. The end card has the brain and wordmark, "Coin or nail?" and a FOLLOW button.
- **Sound:** the voice is in the foreground, with the score and effects ducked under it. There are Nokia SMS beeps at both "Recharge Successful" screens. There are no meme sounds in this version.
- **Brand assets:** `brand/` (brain, wordmark, the user's logo source).

Earlier cuts of this project: `reels/output/recharge-doc-16x9.mp4` (16:9, music + memes), `recharge-doc-70s.mp4` and `recharge-doc.mp4` (vertical).

**Hook:** the user's own 10 s clip (`assets/hook/hook_source.mp4`, not in git) is played clean with its own audio: a ₹10 card is scratched, then `*121*PIN#` is dialled on a Nokia 3310, then "Recharge Successful". It cuts straight into the explanation; the earlier Blender scratch hook (`s01a`, `s01b`) is no longer in the edit.
**Meme sounds:** ten user-supplied clips plus an "alag hi level" ending (`assets/sfx/memes`, not in git) are placed on story beats in `audio.py`, with the music and effects ducked under them.

The rest of the edit uses the Blender plates:
- **Speed camera:** speed ramps that remap the plates in time, 2D punch-ins, crash zooms and drifts with speed-driven motion blur and speed lines, and whip-pan transitions with a light streak and a whoosh and hit on every cut. The guillotine and success moments get an impact shake.
- **Motion graphics:** slam-in numbered chapter titles, kinetic captions with amber highlight slabs, and a viewfinder HUD on the system scenes. Also signal rings, a burst and "DONE" stamp, and a "1 NEW MESSAGE" chip.
- **Sound:** a new 70 s score. The SMS arrival plays the user-supplied Nokia message tone (`assets/sfx/nokia_sms.wav`, cut from the uploaded MP3 and not in git); without it an original chime is used.
The original version is kept unchanged in `projects/recharge-3d/` (`output/recharge-3d.mp4`).

Story order follows the approved brief. In this version the narration is the Hinglish voiceover, shown as word-by-word captions.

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
cd .. && python3 vo/tools/align_vo.py vo/voiceover_hinglish.mp3 --reel=71 --beep1=7.65   # voice -> vo/build/
python3 timeline.py                # scenes, plates, camera moves, events, voiceover lines -> timeline.json
python3 audio.py                            # sound design + score -> remotion/public/audio/mix.wav
cd remotion && node syncmeta.mjs && node proxy.mjs --final
npx remotion render src/index.ts RechargeDoc out/justknowit-recharge-16x9.mp4 --browser-executable=<chrome-headless-shell>
```

- `blender/scenes.py` builds every set procedurally and loads the user-supplied models.
- Fast mode (`FAST = True`) renders at 540×960 with ≤7 samples, and 24 fps shots on alternate frames.
- `remotion/src/Doc.tsx` and `ui.tsx` hold the edit, captions and per-scene graphics. `npm run studio` previews it.

## User-supplied 3D models (not in git: no licence file was included; please check each source)
`assets/nokia-6230` (FBX) · `assets/iphone-12` (OBJ) · `assets/antique-desk` (USDZ, Sketchfab) · `assets/server-rack` (Collada → glTF) · `assets/server-racking-system` (FBX) · `assets/radio-tower` (FBX) · `assets/hand` (OBJ).
Not used: a Chinese feng-shui coin (CC-BY 3.0, Artec 3D), because the brief asks for an Indian coin, and a sci-fi supercomputer, because the brief rules out generic futuristic looks.

## Accuracy notes
All PINs are fictional. `*1XX*` stands in for operator short codes. The network and server views are labelled illustrative. Activation-before-sale is described as "in some systems". Shop rates and the talktime split are marked illustrative.
