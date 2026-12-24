# Just Know It: how a supermarket makes you spend

9:16, 1080x1920 reel drawn in Three.js on the `explainer-video` engine (`~/.cache/doorlessai/explainer-video`, or set `EXPLAINER_ROOT`).

- `lines.json`: the script (Hinglish captions and Devanagari for the voice)
- `tools/timing.py`: writes `timing.json`; every shot and caption follows it. Run it with no arguments for estimated timing, or with real start-end pairs once the voice exists
- `tools/stills.mjs out.jpg hook:.9,stat:.85`: contact sheet of chosen moments
- `render.mjs out.mp4 [voice.wav]`: final render

Setup needs `CHROME_PATH=/opt/pw-browsers/chromium` in the cloud container.

## Sources
- Slow music, about 38% more sales than fast music: Milliman 1982, *Journal of Marketing* 46, 86-91; percentage taken from a secondary summary (blog.hubspot.com/marketing/music-psychology-marketing). A 2012 field study found the effect only for minor-key music.
- 55% unplanned grocery purchases, US: POPAI 2012 Shopper Engagement Study.
- Milk at the back: common placement, but the reason is debated (cold storage vs. footfall, NPR Planet Money 2014), so the script only describes it.
- The bill, brands and prices on screen are invented examples.
