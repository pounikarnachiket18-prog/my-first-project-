# Visual quality report: first cut → premium upgrade

First cut reviewed frame by frame (contact sheets per shot). Nothing from it was deleted: `shots.py`, `sets.py`, `aircraft.py` stay as the base layer; `shots2.py` and `sets2.py` build on them. "Kept" = shot reused, "Rebuilt" = new set, lighting or camera.

| Scene | Shots | Length | Defects found in the first cut | Decision and fix |
|---|---|---|---|---|
| Command centre | A1–A5, B2, B4, C1, C2, C5, C6 | 37 s | Far too dark; crude mannequins; few screens; bare walls | A1 B2 C2 C5 kept. Rest rebuilt: anatomical operators in uniform, equipment racks, side displays, cables, keyboards, brighter green/red practical light, real close-ups |
| Decoy illusion | B1 B3 B5 B7 | 15.5 s | Clouds looked like modelling clay; weak silhouettes | Rebuilt: ray-marched cumulus, moon backlight, long lenses |
| Air-defence alert | B6 | 3 s | Empty dark ground, plain trucks | Rebuilt: camouflaged launchers, cracked concrete, floodlights, crew |
| Decoy reveal | C3 C4 | 10.5 s | Flat paint, no surface detail | Rebuilt: Just KnowIt livery kept on the decoy, with rivets, access panels, worn metal |
| IAF base and take-off | D1–D8 + new D3b, D5b | 20.5 s | Nearly empty base; block-like pilots; no preparation sequence | Rebuilt: lit hangar line, tower, taxiways, vehicles, crew. New canopy-closing and head-on taxi shots. Panel lines, stencils and weathering on both fighters |
| Climb and BrahMos | E1–E4 | 11.8 s | Plastic aircraft, thin clouds, plain missile | Rebuilt: cloudscape, detailed missile body, separate ignition light |
| Strike | E5 E6 + new E4b | 7 s | Plain boxes, no people, blob explosions | Rebuilt: walled hill compound, forest, new fire simulation. E4b shows people and vehicles leaving; no injuries are shown |
| Retaliation, J&K | F1–F4 | 12 s | Night, black terrain, no sense of Kashmir | Rebuilt in daylight: valley, river, fields, village, conifers, mist, snow peaks |
| S-400 and Akash | G1–G6 | 17 s | Too dark; the systems looked alike | Rebuilt in daylight: tube launchers against tracked rail launchers, camouflage, crew, terrain |
| HQ-9-family site | H1–H3 | 9 s | Sparse, unlit | Rebuilt: walled site, town skyline, new blasts and debris |
| Nur Khan (dramatised) | I1–I3 | 11 s | Dark, few buildings | Rebuilt: hangars, transports, taxiways, dense town, dawn light |

## Problems found and corrected during the upgrade
- Su-30 port wing folded over the starboard wing in D8: a light set-up line was rotating the wrong object. All similar lines were replaced.
- Cloud cards cut through each other in straight lines: they now stay parallel.
- Fireballs showed straight card edges: they now have broken, noise-shaped edges.
- Puddles repeated like spots from the air: removed from aerial views.

## Known limits
- Rendered on CPU at 720×1280 and enlarged to 1080×1920 with sharpening and grain. Not native 1080p.
- People are full 3D figures but not photo-real in close-up, so they are framed in profile, at mid distance or in motion.
- Layouts of all bases and sites are invented composites.
