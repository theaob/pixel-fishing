# Temel art

`temel_sheet.png` is Onur's character sheet (heads, mouth and eye frames, arms, clothes, tea props), with transparency.

Rebuild the dialogue prototype (`prototype/story.html`) after changing the sheet (needs Pillow, NumPy, SciPy):

```sh
cd art/temel
python3 cut_parts.py temel_sheet.png /tmp/parts           # slice every sprite by its alpha
python3 align_face.py /tmp/parts /tmp/align.json           # (only for layering experiments; story_atlas.py ignores it)
python3 story_atlas.py /tmp/parts /tmp/align.json /tmp/story_assets.json /tmp/preview.png
python3 build_story.py story.src.html /tmp/story_assets.json ../../prototype/story.html
```

The portrait is layered: body (shirt, vest, scarf), then one complete head from the sheet per expression (front, happy, surprised, angry, three-quarter, profile, sipping), then an arm pose (wave, point, tea, saucer, pour, fish, rope). The sheet's separate eye and mouth close-ups are not used: they are drawn at another size and left seams when pasted onto the head.
