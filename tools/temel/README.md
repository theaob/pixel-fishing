# Temel art pipeline

Builds the story-scene assets from `art/temel/character_sheet.png`. Run from `tools/temel/` in this order:

1. `seg.py <sheet>` cuts the sheet's checker background and writes the foreground mask `fg.npy`.
2. `align.py` lines up the six mouth frames on the beanie, eyes and nose.
3. `comp.py` locks the head and swaps only the mouth and jaw area from each frame.
4. `export.py` extracts the 32-colour palette, writes the parts PNGs, and snaps the talk frames to the palette.
5. `story_assets.py` packs the talk frames, head poses and tea frames into `story_assets.json`.

Then inline the assets into the page:
`python3 -c "import json;a=json.load(open('story_assets.json'));open('../../prototype/story.html','w').write(open('story.src.html').read().replace('__ASSETS__',json.dumps(a)))"`

Needs numpy, pillow, scipy and scikit-learn. The scripts expect the sheet at the path given to `seg.py`, and `out/` beside them.
