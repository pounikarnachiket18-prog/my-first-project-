# Recharge Card Documentary: Upgrade Production Plan (Stage 1)

Status: **approved, in production.** Decisions (2026-11-29): voiceover as on-screen Hinglish text for now (a voice track can be dropped in later) · assembly in **Remotion** · **about 85–90 s**, full voiceover text kept word for word · 3D at **24 fps for hero shots, 15 fps elsewhere**.
The upgraded version will live in `reels/projects/recharge-doc/`. The original (`projects/recharge-3d/`, `output/recharge-3d.mp4`) stays as it is.

---

## 1. Audit of the current version (v1)

**Pipeline**
| Part | File | What it does |
|---|---|---|
| 3D | `recharge-3d/blender/build.py` (905 lines) | Procedural Blender 5.3 sets rendered with Cycles CPU at 720×1280, 15 fps. 13 shots, 455 MB of frames |
| Textures | `recharge-3d/textures/` | Card faces, a 60-frame scratch-reveal sequence and phone LCD screens, all generated from HTML |
| Compositor | `recharge-3d/index.html` + `tools/render.mjs` | HTML/GSAP overlays on the 3D plates, captured frame by frame with Playwright and encoded with ffmpeg |
| Audio | `tools/sfx.py` | Synthesized sound effects plus a procedural piano score |
| Labels | `build.py` → `renders/*.json` → `meta.mjs` | Projects 3D points to screen so labels stay pinned to objects |

**Weaknesses found in the rendered video**
1. **Repetition:** four of the seven explainer scenes use the same dark floor with a glowing cyan grid (layers, route, network, wallets). The brief asks to avoid exactly this.
2. **Static plates:** the server room, server close-up, blueprint title and outro are single stills with a 2D zoom, not real camera moves.
3. **One label template everywhere:** pinned label chips and glass HUD panels repeat across scenes, which feels slide-like.
4. **Missing story beats from the brief:** no printing or manufacturing line, no hand or customer, no digit-to-digital transition, a beige box standing in for an Indian shop, no split-screen recharge explanation, and no modern smartphone or UPI ending.
5. **No voiceover:** the story lives only in captions.
6. **Technical:** 3D at 15 fps shown at 30 fps (slight stutter on camera moves), 720p upscaled (soft), a generic coin, and a small, hard-to-read phone LCD.
7. **Sound:** thin synthesized effects, no ambience beds, and a simple looping piano.

**Reusable as-is or with polish:** the desk set and window light, card textures and the scratch sequence, the phone model and LCD pipeline (needs more period-accurate detail), the server room, the label-projection system, the renderer and sound-effect mixer, and the fonts.

---

## 2. Voiceover timing (key finding)

The approved Hinglish voiceover is **282 words**. At a natural Hinglish pace of 3.0–3.4 words per second it runs **83–94 s**. The brief's scene slots add up to **65 s**.

| Scene | Words | Spoken length | Brief slot |
|---|---|---|---|
| 01 Hook | 37 | 11–12 s | 8 s |
| 02 Birth of the PIN | 39 | 11–13 s | 9 s |
| 03 Printed & hidden | 42 | 12–14 s | 8 s |
| 04 Distribution | 45 | 13–15 s | 9 s |
| 05 Recharge process | 43 | 13–14 s | 12 s |
| 06 Talktime & data | 36 | 11–12 s | 9 s |
| 07 Ending | 40 | 12–13 s | 10 s |

The full voiceover can't fit in 65–70 s without either a very rushed read or trimmed lines. **This needs your decision** (question 3 below).

---

## 3. Visual language (original, not copied)

**"Warm memory, cool machinery."**
- **The physical world** (card, coin, phone, shop, desk) is warm, practical light on real materials: paper fibre, latex coating, worn plastic, brass, and tube-light green in the shop.
- **The system world** (PIN generation, network, verification) is cool, clean, editorial graphics: off-white and slate "architectural model" sets, amber as the single accent colour for *the PIN*, and no glowing grid floors.
- **The PIN is the throughline.** The same fictional demo PIN `8413 2097 5562 3108` appears in every scene: on the card, in the database, on the press plate, on the phone, at the verification server. Match cuts carry it between the two worlds.
- **Typography:** an editorial serif for scene titles, a monospace for data, and the LCD pixel font for the phone. A different graphic approach per scene (see shot plan).

---

## 4. Shot plan (story order preserved)

| # | Scene | 3D (Blender) | Camera | Motion graphics | Sound |
|---|---|---|---|---|---|
| 01 | **Hook** | Extreme macro of the card. A realistic ₹1 coin (proper rim, embossed design) scratches it, latex flakes curl off, digits appear one by one. Push into one digit, which breaks into points of light | Macro lens, f/2, slow push and focus pull | Digit-to-particle match cut into the system world | Coin scrape, paper friction, low impact, bass transition |
| 02 | **Birth of the PIN** | Server hall in a clean "architectural" look. A fast dolly down the aisle, then an orbit around one rack where the PIN is selected | Fast track, then a controlled orbit | Generator visual (a candidate PIN is checked against existing records, only unique ones pass), database row with **UNUSED** status, uniqueness counter | Server hum, data ticks, soft pulses |
| 03 | **Printed & hidden** | Printing line: sheets feed into rollers, PINs print, a coating roller lays silver, the guillotine cuts, cards stack. Then an exploded view: paper → PIN ink → varnish → silver, which reassembles | Industrial tracking, roller close-up, overhead, macro of the coating | Exploded layer callouts drawn as leader lines from the real 3D layers | Roller clatter, paper whoosh, guillotine chop |
| 04 | **Distribution** | Isometric miniature of India: operator building → warehouse → wholesale counter → **neighbourhood recharge shop** (shutter, tube light, "RECHARGE HERE" board, card strips, glass counter) → customer's hand. *One* card is the hero object throughout | Continuous isometric camera that dives into each location | Map route line; separate "activation" explainer (INACTIVE → ACTIVE) marked as "in some systems" | Truck rumble, shop ambience, card slide |
| 05 | **Recharge process** (main explainer) | **Split screen.** Left: a hand on an authentic feature phone dialling `*1XX*PIN#`. Right: a 3D network model: phone → tower → operator gateway → recharge server → PIN database | Locked split, with slow push on each side | Request packet with a visible payload (PIN + mobile number), verification checklist, database lookup highlight, ✓ response returning. Labelled "illustrative" | Keypad DTMF, dialling tone, network pulses, verify blips |
| 06 | **Talktime & data** | Two glass vessels: one fills with golden coins (rigid-body physics), the other with blue data cubes. Both pipe into the phone. Then a dramatic close-up of the LCD: **RECHARGE SUCCESSFUL** | Push-in, rack focus to the screen | Balance counters, ₹ and MB units | Coin clinks, digital fill, confirmation chime, low thump |
| 07 | **Ending** | Back to the sunlit desk: old card, coin and feature phone. A modern smartphone slides in showing a UPI recharge screen. Split light: warm on the old side, cool daylight on the new | Slow lateral track, final static hero composition | End card: *"Technology changed. But some memories remain."* | Warm music resolve, UPI "ding" vs old chime |

The visual approach changes per scene: a macro product film, an architectural data film, an industrial process, an isometric map, a split-screen system diagram, physics data viz, and a nostalgic tabletop.

---

## 5. Accuracy guardrails

- All PINs are fictional demo numbers. `*1XX*` stands in for operator short codes, and the card says codes varied by operator.
- The network and server visuals are labelled **"Illustrative: systems varied by operator."**
- Activation-before-sale is stated as **"in some systems"** (matching your voiceover).
- The ₹10 → talktime breakdown is only shown as approximate, if at all.
- No real operator, phone or UPI-app branding. The smartphone shows a generic UPI-style screen.

---

## 6. Technical pipeline (proposed)

1. **Blender** `recharge-doc/blender/` reuses v1's modelling helpers and adds the new sets (printing line, Indian shop, isometric map, split-screen network, physics vessels, smartphone).
   - Better materials: procedural paper fibre, latex coating with flake geometry, a worn-plastic phone, and an accurate ₹1 coin.
   - Volumetric light only where it earns its cost (shop tube light, window light).
2. **Remotion** (React) for the final assembly: precise scene timing, voiceover sync, typography, transitions, sound placement and a final grade. Remotion Studio lets you scrub and adjust timing yourself. Sound effects and music come from the existing original synth library, expanded with ambience beds (server hum, shop, printing press).
3. **QC loop per stage:** low-res previews → inspect frames → fix → final render of that section → inspect. Then a full render, inspected end to end (black frames, clipping, overlaps, sync, audio peaks).

**Render budget** (CPU only, measured on v1 at about 15 s per frame at 720p): the new scope is roughly **600–900 3D frames**. That's **3–6 hours of rendering**, depending on frame rate and resolution (question 4), split across the stages.

---

## 7. Open decisions (answer before Stage 2)

1. **Voiceover source:** you record it, an AI voice, or on-screen text only for now?
2. **Assembly:** port to Remotion as the brief says, or keep the working HTML compositor?
3. **Length vs voiceover:** about 85–90 s with the full voiceover, or 65–70 s with tightened lines?
4. **3D frame rate / render time:** 24 fps hero shots plus 15 fps elsewhere (about 4–5 h), everything at 24 fps (about 8–10 h), or 15 fps like v1 (about 3 h)?
