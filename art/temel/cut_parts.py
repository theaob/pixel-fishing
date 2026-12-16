import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGBA'))
a = im[..., 3]
lab, n = ndi.label(ndi.binary_dilation(a > 40, iterations=2))
objs = ndi.find_objects(lab)
boxes = []
for i, sl in enumerate(objs):
    if (lab[sl] == i + 1).sum() < 150: continue
    boxes.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, i + 1))
def pick(y0, y1, minh=30):
    r = [b for b in boxes if y0 <= b[1] < y1 and b[3] - b[1] >= minh]
    return sorted(r, key=lambda b: b[0])
names = {
 'head': (40, 170, ['front','q1','q2','side','back_q','back','sip','surprised','happy','angry','sip_wink']),
 'mouth': (190, 260, ['m0','m_sip','m1','m2','m3','m4','m5','m_blow']),
 'eyes': (280, 345, ['open','down','side','closed','squint','worried','wide','closed2']),
 'arm': (360, 480, ['tea','tea_saucer2','tea_tilt','pour','saucer','rest','wave','point','rope','fish']),
 'body': (500, 615, ['bare','shirt','sleeve_l','sleeve_r','vest','trousers','boot_l','boot_r','cap','scarf']),
 'prop': (640, 745, ['teapot','teapot_pour','tea_glass','tea_saucer','tray','spoon','rod','net','bucket','fish']),
}
import os; os.makedirs(out, exist_ok=True)
meta = {}
for grp, (y0, y1, nm) in names.items():
    bs = pick(y0, y1, 25 if grp != 'prop' else 15)
    if grp == 'prop':  # merge the fish pair components at the far right
        fishb = [b for b in bs if b[0] > 1200]; bs = [b for b in bs if b[0] <= 1200]
        if fishb: bs.append((min(b[0] for b in fishb), min(b[1] for b in fishb), max(b[2] for b in fishb), max(b[3] for b in fishb), [b[4] for b in fishb]))
    if len(bs) != len(nm): print('MISMATCH', grp, len(bs), len(nm), bs); continue
    for b, name in zip(bs, nm):
        x0, y0b, x1, y1b, ids = b
        ids = ids if isinstance(ids, list) else [ids]
        sl = (slice(y0b, y1b), slice(x0, x1))
        m = np.isin(lab[sl], ids)
        crop = im[sl].copy(); crop[..., 3] = np.where(m, crop[..., 3], 0)
        Image.fromarray(crop).save(f'{out}/{grp}_{name}.png')
        meta[f'{grp}_{name}'] = [int(x0), int(y0b), int(x1 - x0), int(y1b - y0b)]
json.dump(meta, open(f'{out}/boxes.json', 'w'), indent=0)
print(len(meta))
