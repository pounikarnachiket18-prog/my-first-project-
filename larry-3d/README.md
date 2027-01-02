# 18-inch story reel (Blender, work in progress)
Realistic 3D look development. 
- `blender/kit.py` materials, modelling, lights, camera; `people.py` characters; `sets.py` supermarket, cooler gap; `stills.py` test stills; `labels.py` draws the fictional packaging in `tex/`.
- Setup: Python 3.13, `pip install bpy==5.1.2 numpy pillow`; `npm pack ara3d-data` (CC0 MakeHuman data), then set `HUMANS` to its `assets` folder.
- Render: `python blender/stills.py store|gap|home OUT_DIR 55`
- The stretched eyelid (cheek streak) came from corrupt vertex 0 in the packed morphs; repaired in `people.py`.

## Shot-for-shot version
`blender/ref_shots.py ID OUT --step 2` renders A1-A3 (opening) and Z1 (skeleton ending); `post/preview.py` adds voice, captions and sound.
