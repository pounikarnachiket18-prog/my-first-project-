# 18-inch story reel (Blender, work in progress)
Realistic 3D look development. Nothing is animated yet.
- `blender/kit.py` materials, modelling, lights, camera; `people.py` characters; `sets.py` supermarket, cooler gap; `stills.py` test stills; `labels.py` draws the fictional packaging in `tex/`.
- Setup: Python 3.13, `pip install bpy==5.1.2 numpy pillow`; `npm pack ara3d-data` (CC0 MakeHuman data), then set `HUMANS` to its `assets` folder.
- Render: `python blender/stills.py store|gap|home OUT_DIR 55`
- Open issue: streak on the mother's cheek (stretched eyelid points); fix not yet confirmed.
