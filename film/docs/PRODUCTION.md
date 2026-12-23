# Operation Sindoor: The Art of Deception (production book)

Vertical 9:16, 1080×1920, 24 fps, 3,618 frames (150.75 s). Blender for every model, set, animation and render; Remotion for edit, titles, captions and mix.

## Pipeline
| Step | File | Command |
|---|---|---|
| Models | `blender/aircraft.py`, `blender/sets.py`, `blender/core.py` | imported by the shots |
| Textures, radar screens, explosions | `blender/cards.py`, `screens.py`, `fxgen.py` | written to the texture folder |
| Shots | `blender/shots.py` | `python shots.py C3 --out frames` (add `--still 3 --pct 50` for a preview) |
| Timing | `post/edl.py` → `edl.json` | single source of timing |
| Score and effects | `audio/sound.py` | `python sound.py music` / `sfx` |
| Captions | `post/captions.py` | reads `audio/script.json` + `durs.json` |
| Grade, voice treatment | `post/post.py`, `post/finish.sh` | `finish.sh FRAMES PYTHON` |
| Edit and export | `remotion/` | `npx remotion render src/index.ts OperationSindoor` |

## Locked master assets
| Asset | Builder | Used in |
|---|---|---|
| Rafale (IAF, single-seat, canards, tail tricolour) | `rafale()` | D1 D2 D5 D6 D7 E1 |
| Su-30MKI (twin tails, canards, tandem seats) | `su30()` | D1 D3 D4 D5 D8 E1 E2 |
| BrahMos-A | `brahmos()` | E2 E3 E4 |
| Decoy, Just KnowIt livery | `decoy_jki()` | C3 C4 (dark silhouettes in B1 B3 B5 B7) |
| S-400-type launcher and radar | `s400_launcher()`, `s400_radar()` | G1 G2 G3, F2 |
| Akash launcher and missile | `akash_launcher()`, `akash_missile()` | G4 G5 |
| HQ-9-family launcher and radar | same builders, `hq9=True` | B6 H1 H2 H3 |
| Command rooms (Urdu / Hindi) | `command_room()` | A2–A5 B4 C1 C6 / F3 |

The decoy is deliberately generic: reports do not give a confirmed type.

## Style guide
- Night: deep blue, warm practical lights, one key plus moon. Dawn: amber horizon, cool sky. Command rooms: green, then red on alert.
- Aircraft in the "illusion" act are unlit silhouettes. The livery appears only at the reveal, after 0.75 s of silence.
- Text sits between 165 px from the top and 455 px from the bottom, clear of the Shorts and Reels controls.
- Urdu signage in Pakistan, Hindi and trilingual signage in India. No official insignia are invented.

## Storyboard, camera plan and timing
- **A1** 0.00–3.50 s: Radar sweep, extreme close-up. Camera: push across glass.
- **A2** 3.50–7.00 s: Pakistani command centre, main wall. Camera: dolly in.
- **A3** 7.00–10.00 s: Console over the shoulder. Camera: slow slide.
- **A4** 10.00–12.00 s: Operator and commander, near-silhouette. Camera: slow push.
- **A5** 12.00–15.00 s: Whole room. Camera: vertical crane up.
- **B1** 15.00–19.00 s: Silhouettes cross the moon. Camera: side track.
- **B2** 19.00–22.00 s: Unknown tracks multiply. Camera: push and roll.
- **B3** 22.00–26.00 s: Formation under the moon. Camera: from below.
- **B4** 26.00–28.50 s: Operators face the wall. Camera: slide.
- **B5** 28.50–32.50 s: Head-on out of cloud, nav lights. Camera: locked, low pass.
- **B6** 32.50–35.50 s: Air-defence launchers rise. Camera: low push.
- **B7** 35.50–39.00 s: Formation over the cloud deck. Camera: chase from behind.
- **C1** 39.00–42.00 s: Red alert. Camera: dolly in.
- **C2** 42.00–44.50 s: Push into the screen. Camera: fast push, cut to silence.
- **BLACK** 44.50–45.25 s: Silence. Camera: black.
- **C3** 45.25–52.25 s: REVEAL: Just KnowIt decoy, no cockpit. Camera: 85° orbit and pull-in.
- **C4** 52.25–55.75 s: Nose to wing detail. Camera: slide along fuselage.
- **C5** 55.75–59.00 s: Radar sites light up on the map. Camera: pull back.
- **C6** 59.00–62.25 s: Room realises. Camera: crane back.
- **D1** 62.25–65.25 s: IAF base at dawn. Camera: aerial push.
- **D2** 65.25–67.75 s: Rafale nose and canopy. Camera: low arc.
- **D3** 67.75–70.25 s: Pilots walk to the Su-30MKI. Camera: follow from behind.
- **D4** 70.25–72.25 s: Engine start. Camera: behind nozzles.
- **D5** 72.25–74.75 s: Su-30MKI taxi. Camera: low three-quarter.
- **D6** 74.75–76.00 s: Rafale wheels at speed. Camera: gear-level tracking.
- **D7** 76.00–79.75 s: Rafale rotates and lifts. Camera: side track.
- **D8** 79.75–82.75 s: Su-30MKI climbs overhead, gear up. Camera: low pass, vertical follow.
- **E1** 82.75–86.25 s: Rafale and Su-30MKI above cloud. Camera: front quarter to side.
- **E2** 86.25–89.75 s: BrahMos release and ignition. Camera: below, pan with missile.
- **E3** 89.75–92.75 s: BrahMos in flight. Camera: nose to tail.
- **E4** 92.75–95.25 s: Low over terrain. Camera: chase.
- **E5** 95.25–98.75 s: Strike. Camera: locked with shake.
- **E6** 98.75–101.50 s: Aftermath. Camera: aerial pull.
- **F1** 101.50–104.50 s: Drones over the mountains. Camera: head-on.
- **F2** 104.50–107.50 s: Indian post, soldiers run. Camera: side.
- **F3** 107.50–110.25 s: Indian command room. Camera: dolly in.
- **F4** 110.25–113.50 s: Kashmir valley, bursts above. Camera: slow rise.
- **G1** 113.50–117.00 s: S-400 tubes raise. Camera: low arc.
- **G2** 117.00–119.25 s: Radar turns. Camera: low arc.
- **G3** 119.25–122.75 s: Cold launch, then ignition. Camera: tilt with missile.
- **G4** 122.75–125.50 s: Akash slews. Camera: low arc.
- **G5** 125.50–128.00 s: Akash launch. Camera: side, pan.
- **G6** 128.00–130.50 s: Interceptions. Camera: upward.
- **H1** 130.50–133.25 s: Launcher site near a city. Camera: descending aerial.
- **H2** 133.25–136.75 s: Site hit. Camera: low, shake.
- **H3** 136.75–139.50 s: Burning site. Camera: ground push.
- **I1** 139.50–142.75 s: Nur Khan before. Camera: long aerial descent.
- **I2** 142.75–146.25 s: Strikes. Camera: wide, shake.
- **I3** 146.25–150.75 s: Smoke at dawn. Camera: pull back, fade.
