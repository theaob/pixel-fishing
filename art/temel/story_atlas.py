# Builds the layered Temel portrait for the dialogue prototype from the cut sheet parts.
# Usage: story_atlas.py <parts dir> <align.json> <out.json> <preview.png>
# Every layer has a placement (dx, dy) in portrait space, so the page just draws layers in order.
import sys, json, base64, io, numpy as np
from PIL import Image, ImageFilter, ImageDraw
P, AL, OUT, PREV = sys.argv[1:5]
L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
al = json.load(open(AL)); ms, mx, my = al['mouth']; es, ex, ey = al['eyes']
K = 1 / ms
W, H = 230, 240
HX, HY = 67, 6
scale = lambda im, k=K: im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
def feather(im, r):
    a = Image.new('L', im.size, 0); ImageDraw.Draw(a).rounded_rectangle((r, r, im.width - 1 - r, im.height - 1 - r), radius=r * 2, fill=255)
    a = np.minimum(np.array(a.filter(ImageFilter.GaussianBlur(r / 1.5))), np.array(im.getchannel('A')))
    im = im.copy(); im.putalpha(Image.fromarray(a)); return im
layers = {}
def put(name, im, dx, dy): layers[name] = (im, int(round(dx)), int(round(dy)))
head = scale(L('head_front')); cx = HX + head.width / 2
# body under the head
sh, ve, sc = L('body_shirt'), L('body_vest'), L('body_scarf')
by = HY + head.height - 22
put('shirt', sh, cx - sh.width / 2, by)
put('vest', ve, cx - ve.width / 2 + 1, by + 4)
scs = scale(sc, 0.7); put('scarf', scs, cx - scs.width / 2, by + 2)
put('head', head, HX, HY)
# alternative whole heads (their own faces), bottom-aligned with the base head
def cap_fit(h):  # line up an alternative head with the base head by its cap (top third)
    A = np.array(head).astype(float); B = np.array(h).astype(float); ch = int(head.height * 0.33); best = None
    for dy in range(-14, 15):
        for dx in range(-24, 25):
            ys, xs = max(0, dy), max(0, dx)
            a = A[ys:ch, xs:min(A.shape[1], B.shape[1] + dx)]; b = B[ys - dy:ch - dy, xs - dx:xs - dx + a.shape[1]]
            if b.shape != a.shape or a.size == 0: continue
            m = (a[..., 3] > 200) | (b[..., 3] > 200)
            d = np.abs(a - b).mean(-1)[m].mean()
            if best is None or d < best[0]: best = (d, dx, dy)
    return best[1], best[2]
for n in ['angry', 'surprised', 'happy', 'sip_wink', 'q1', 'side']:
    h = scale(L('head_' + n)); dx, dy = cap_fit(h) if n not in ('side',) else (head.width // 2 - h.width // 2 + 6, head.height - h.height)
    put('head_' + n, h, HX + dx, HY + dy)
# mouths: feather the top edge into the cheeks, keep the jaw outline
for n in ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 'm_blow', 'm_sip']:
    m = L('mouth_' + n); a = np.array(m.getchannel('A')).astype(float); h, w = a.shape
    a *= np.clip((np.arange(h) - 2) / 10, 0, 1)[:, None]
    side = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 8, 0, 1)[None]
    a = np.where(np.arange(h)[:, None] < h * 0.6, a * side, a)
    m.putalpha(Image.fromarray(a.astype(np.uint8)))
    put('mouth_' + n, m, HX + mx * K, HY + my * K)
for n in ['open', 'down', 'side', 'closed', 'squint', 'worried', 'wide', 'closed2']:
    e = L('eyes_' + n); e = e.crop((3, 3, e.width - 3, e.height - 3)); s = es * K
    put('eyes_' + n, feather(scale(e, s), 4), HX + ex * K + 3 * s, HY + ey * K + 3 * s)
# arms and props (viewer's right is Temel's left hand)
put('arm_wave', L('arm_wave'), cx + 40, by - 52)
put('arm_point', L('arm_point'), cx + 30, by + 22)
put('arm_tea', L('arm_tea'), cx + 18, by + 22)
put('arm_saucer', L('arm_saucer'), cx + 8, by + 34)
put('arm_fish', scale(L('arm_fish'), 0.85), cx + 34, by - 30)
put('arm_rope', scale(L('arm_rope'), 0.85), cx + 32, by - 14)
tp = scale(L('prop_teapot_pour'), 0.85); put('pour', tp, cx + 30, by - 8)
# pack
items = sorted(layers.items(), key=lambda kv: -kv[1][0].height)
AW = 512; x = y = rowh = 0; f = {}
for n, (im, dx, dy) in items:
    if x + im.width + 2 > AW: x = 0; y += rowh + 2; rowh = 0
    f[n] = [x, y, im.width, im.height, dx, dy]; x += im.width + 2; rowh = max(rowh, im.height)
AH = y + rowh
atlas = Image.new('RGBA', (AW, AH))
for n, (im, dx, dy) in layers.items(): atlas.alpha_composite(im, tuple(f[n][:2]))
b = io.BytesIO(); atlas.save(b, 'WEBP', quality=92, method=6)
json.dump({'atlas': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), 'w': W, 'h': H, 'f': f}, open(OUT, 'w'), separators=(',', ':'))
# preview of a few combos
def comp(names):
    c = Image.new('RGBA', (W, H), (60, 120, 140, 255))
    for n in names: im, dx, dy = layers[n]; c.alpha_composite(im, (dx, dy))
    return c
combos = [['shirt', 'vest', 'scarf', 'head', 'eyes_open', 'mouth_m0'],
          ['shirt', 'vest', 'scarf', 'head', 'eyes_squint', 'mouth_m4', 'arm_wave'],
          ['shirt', 'vest', 'scarf', 'head', 'eyes_side', 'mouth_m1', 'arm_point'],
          ['shirt', 'vest', 'scarf', 'head', 'eyes_closed', 'mouth_m_sip'],
          ['shirt', 'vest', 'scarf', 'head', 'eyes_open', 'mouth_m2', 'arm_tea'],
          ['shirt', 'vest', 'scarf', 'head_angry', 'arm_fish'],
          ['shirt', 'vest', 'scarf', 'head_sip_wink'], ['shirt', 'vest', 'scarf', 'head_q1'], ['shirt', 'vest', 'scarf', 'head_side'], ['shirt', 'vest', 'scarf', 'head_happy'],
          ['shirt', 'vest', 'scarf', 'head', 'eyes_wide', 'mouth_m_blow', 'pour']]
S = Image.new('RGBA', (W * len(combos), H))
for i, c in enumerate(combos): S.paste(comp(c), (i * W, 0))
S.save(PREV); print(AW, AH, b.tell())
