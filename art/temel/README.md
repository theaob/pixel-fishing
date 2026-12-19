# Temel art

`temel_sheet.png` is Onur's layered pixel-art sheet (v3): head angles, whole-head expressions, mouth frames, eyes and brows, hands and arms, body and clothing layers, a tea prop and boat motion frames.

Rebuild the dialogue prototype (`prototype/story.html`) after changing the sheet (needs Pillow, NumPy, SciPy):

```sh
cd art/temel
python3 cut_parts.py temel_sheet.png /tmp/parts     # hard alpha (the soft halo carries background colour), labels removed, parts named row by row
python3 story_atlas.py /tmp/parts /tmp/story_assets.json /tmp/preview.png
python3 build_story.py story.src.html /tmp/story_assets.json ../../prototype/story.html
```

How the portrait is put together:

- **Face** (`face_layers.py`): the front head with its eyes, brows and mustache painted out with skin, then an eye frame, a mouth frame (lip sync) and the head's own nose on top, all scaled to the head. Whole-head expressions and the angled heads are lined up with the front head by the cap.
- **Body**: the vest torso with hands at his sides. A gesture (wave, point, tea glass) swaps his right sleeve for an arm from the sheet; a tea sip puts the hand and glass at his mouth.
- **Background**: the six boat frames rock out at sea.
