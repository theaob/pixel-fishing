# Temel art

`temel_sheet.png` is Onur's character sheet (heads, mouth and eye frames, arms, clothes, tea props), with transparency.

Rebuild the dialogue prototype (`prototype/story.html`) after changing the sheet (needs Pillow, NumPy, SciPy):

```sh
cd art/temel
python3 cut_parts.py temel_sheet.png /tmp/parts           # slice every sprite by its alpha
python3 align_face.py /tmp/parts /tmp/align.json           # find where the mouth and eye frames sit on the front head
python3 story_atlas.py /tmp/parts /tmp/align.json /tmp/story_assets.json /tmp/preview.png
python3 build_story.py story.src.html /tmp/story_assets.json ../../prototype/story.html
```

The portrait is layered: body (shirt, vest, scarf), then the locked front head with eye frames (blinking) and mouth frames (lip sync) laid over it as soft oval patches colour-matched to his skin (`face_layers.py`), or a whole alternative head from the sheet (angry, delighted, thinking, wondering, looking away, sipping), then the arms: each is turned around its cut end and pinned under a shirt sleeve; one hand gestures (wave, point, tea, saucer, fish, rope) while the other rests on his hip, and the teapot pour sits in front.
