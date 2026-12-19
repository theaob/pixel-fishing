# Cuts Onur's layered pixel sheet (v3) into named parts: hard alpha (the sheet's soft halo carries
# background colour), labels removed, components grouped per item, then named row by row.
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
a = np.array(Image.open(src).convert('RGBA'))
a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
# section labels: dark navy pills with white text along the left edge
LABELS = [3, 182, 359, 479, 582, 715, 919, 1070]
for y in LABELS:
    band = a[y:y + 32, :260]
    navy = (band[..., 2] > band[..., 0] + 10) & (band[..., :3].max(-1) < 90) | (band[..., :3].min(-1) > 200)
    m = ndi.binary_dilation(navy, iterations=2)
    # the pill is one blob touching the left edge: keep only the label blob connected to x<20
    lab, n = ndi.label(m); keep = set(np.unique(lab[:, :20])) - {0}
    band[np.isin(lab, list(keep)), 3] = 0
fg = a[..., 3] > 0
lab, n = ndi.label(ndi.binary_dilation(fg, iterations=1))
comps = []
for i, sl in enumerate(ndi.find_objects(lab)):
    if (lab[sl] == i + 1).sum() < 60: continue
    comps.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, [i + 1]])
ROWS = {  # name list per section, y range
    'head':  (30, 182, ['front', 'q1', 'q2', 'side', 'back']),
    'expr':  (205, 360, ['neutral', 'smile', 'laugh', 'surprised', 'worried', 'content', 'angry']),
    'mouth': (390, 480, ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6']),
    'eyes':  (495, 582, ['open', 'right', 'left', 'half', 'sleepy', 'small', 'worried', 'angry', 'raised', 'wide']),
    'arm':   (590, 715, ['hand_open', 'fist', 'point_hand', 'wave', 'tea_hand', 'upper', 'bent', 'straight', 'point', 'point2', 'upper2', 'tea']),
    'body':  (740, 919, ['bare', 'shirt', 'vest', 'arm_l', 'arm_r', 'arm_r2', 'trousers', 'leg_l', 'leg_r', 'cap', 'scarf', 'ring']),
    'tea':   (920, 1070, ['t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8', 'hand']),
    'boat':  (1100, 1285, ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']),
}
meta = {}
for grp, (y0, y1, names) in ROWS.items():
    cs = sorted([c for c in comps if y0 <= (c[1] + c[3]) / 2 < y1], key=lambda c: c[0])
    groups = []
    for c in cs:   # merge items that overlap or nearly touch horizontally (eyes + brows, steam)
        if groups and grp in ('eyes', 'tea') and c[0] < groups[-1][2] + (16 if grp == 'eyes' else 4):
            g = groups[-1]; g[0] = min(g[0], c[0]); g[1] = min(g[1], c[1]); g[2] = max(g[2], c[2]); g[3] = max(g[3], c[3]); g[4] += c[4]
        else: groups.append([*c[:4], list(c[4])])
    groups = [g for g in groups if (np.isin(lab[g[1]:g[3], g[0]:g[2]], g[4])).sum() > 250]
    print(grp, len(groups), len(names), [tuple(g[:4]) for g in groups] if len(groups) != len(names) else '')
    for k, g in enumerate(groups):
        nm = names[k] if k < len(names) else f'x{k}'
        sl = (slice(g[1], g[3]), slice(g[0], g[2]))
        crop = a[sl].copy(); crop[..., 3] = np.where(np.isin(lab[sl], g[4]), crop[..., 3], 0)
        Image.fromarray(crop).save(f'{out}/{grp}_{nm}.png'); meta[f'{grp}_{nm}'] = [int(v) for v in g[:4]]
json.dump(meta, open(f'{out}/boxes.json', 'w'), indent=0)
