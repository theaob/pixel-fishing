import sys, numpy as np, json
from PIL import Image
P = sys.argv[1]
L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
head = L('head_front')
def fit(base, ov, scales, region=None):
    B = np.array(base).astype(float); best = None
    for s in scales:
        o = ov.resize((max(1, round(ov.width * s)), max(1, round(ov.height * s))), Image.LANCZOS)
        O = np.array(o).astype(float); oh, ow = O.shape[:2]
        m = O[..., 3] > 200
        # ignore the crop's rectangle border (eyes) by trimming 3px
        m[:3] = m[-3:] = False; m[:, :3] = m[:, -3:] = False
        for y in range(-5, B.shape[0] - oh + 6):
            for x in range(-5, B.shape[1] - ow + 6):
                ys, xs = max(0, y), max(0, x); ye, xe = min(B.shape[0], y + oh), min(B.shape[1], x + ow)
                if ye - ys < oh * 0.7 or xe - xs < ow * 0.8: continue
                b = B[ys:ye, xs:xe]; oo = O[ys - y:ye - y, xs - x:xe - x]; mm = m[ys - y:ye - y, xs - x:xe - x] & (b[..., 3] > 200)
                if mm.sum() < 300: continue
                d = np.abs(b[..., :3] - oo[..., :3]).mean(-1)[mm].mean()
                if best is None or d < best[0]: best = (d, s, x, y)
    return best
# 1) mouth vs head scaled up: equivalently fit mouth scaled down onto head
bm = fit(head, L('mouth_m0'), np.linspace(0.6, 1.0, 21))
print('mouth', bm)
be = fit(head, L('eyes_open'), np.linspace(0.4, 0.9, 26))
print('eyes', be)
json.dump({'mouth': bm[1:], 'eyes': be[1:]}, open(sys.argv[2] if len(sys.argv) > 2 else 'align.json', 'w'))
