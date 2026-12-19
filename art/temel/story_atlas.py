# Builds the layered Temel portrait for the dialogue prototype from the cut sheet parts.
# Usage: story_atlas.py <parts dir> <align.json from align_face.py> <out.json> <preview.png>
# Every layer has a placement (dx, dy) in portrait space, so the page just draws layers in order.
import sys, json, base64, io, numpy as np
from PIL import Image, ImageFilter, ImageDraw
P, AL, OUT, PREV = sys.argv[1:5]
L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
al = json.load(open(AL)); ms, mx, my = al['mouth']; es, ex, ey = al['eyes']
K = 1  # heads stay at their drawn size: rescaling blurred them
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
# eye and mouth frames: soft oval patches over the locked head, colour-matched to its skin (face_layers.py)
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_layers import build
V = build(P, AL)
MASK_MOUTH = V['ellipse'](45, 88, 25, 19, 4)
MASK_EYES = np.maximum(V['ellipse'](30, 52, 15, 11, 3.5), V['ellipse'](60, 52, 15, 11, 3.5))
for group, fr, mask in (('mouth_', V['MF'], MASK_MOUTH), ('eyes_', V['EF'], MASK_EYES)):
    for n, im in V['finish'](fr, mask).items():
        bb = im.getbbox(); put(group + n, im.crop(bb), HX + bb[0], HY + bb[1])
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
for n in ['angry', 'happy', 'sip', 'sip_wink', 'q1', 'q2', 'side']:
    h = scale(L('head_' + n)); dx, dy = cap_fit(h) if n not in ('side',) else (head.width // 2 - h.width // 2 + 6, head.height - h.height)
    put('head_' + n, h, HX + dx, HY + dy)
# arms: each arm turns around its cut end (anchor) pinned at a shirt sleeve opening, and is drawn
# under the shirt so the sleeve hides the cut. The resting arms put his hands on his hips.
def rig(im, anchor, angle, flip=False):
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); anchor = (im.width - 1 - anchor[0], anchor[1])
    R = max(im.size) * 2 + 4; c = Image.new('RGBA', (R, R)); c.alpha_composite(im, (R // 2 - anchor[0], R // 2 - anchor[1]))
    c = c.rotate(angle, resample=Image.BICUBIC, center=(R // 2, R // 2)); bb = c.getbbox()
    return c.crop(bb), (bb[0] - R // 2, bb[1] - R // 2)
sx = round(cx - sh.width / 2)
SLEEVE = {'R': (sx + 86, by + 46), 'L': (sx + 12, by + 46)}
ARMS = {  # name: (part, anchor, angle, flip, side, dx, dy)
    'rest_r': ('arm_rest', (30, 10), -15, True, 'R', 0, -10),
    'rest_l': ('arm_rest', (30, 10), 15, False, 'L', 0, -10),
    'pose_point': ('arm_point', (2, 25), 0, False, 'R', -8, 0),
    'pose_tea': ('arm_tea', (3, 62), 10, False, 'R', -6, 0),
    'pose_wave': ('arm_wave', (8, 72), 0, False, 'R', -10, 6),
    'pose_fish': ('arm_fish', (3, 30), 0, False, 'R', -6, -2),
    'pose_saucer': ('arm_saucer', (85, 40), 0, True, 'R', -8, 0),
    'pose_rope': ('arm_rope', (2, 62), 0, False, 'R', -6, -8),
}
for n, (part, anc, ang, flip, side, dx, dy) in ARMS.items():
    im, off = rig(L(part), anc, ang, flip); sp = SLEEVE[side]
    put(n, im, sp[0] + dx + off[0], sp[1] + dy + off[1])
tp = scale(L('prop_teapot_pour'), 0.85); put('pose_pour', tp, cx + 30, by - 8)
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
B = ['rest_l', 'rest_r', 'shirt', 'vest', 'scarf']; G = ['rest_l', 'shirt', 'vest', 'scarf']
combos = [B + ['head', 'eyes_open', 'mouth_m0'], ['rest_l', 'pose_wave'] + G[1:] + ['head', 'eyes_closed2', 'mouth_m5'], ['rest_l', 'pose_point'] + G[1:] + ['head', 'eyes_side', 'mouth_m2'],
          B + ['head', 'eyes_wide', 'mouth_m_blow'], ['rest_l', 'pose_saucer'] + G[1:] + ['head', 'eyes_worried', 'mouth_m1'], ['rest_l', 'pose_tea'] + G[1:] + ['head', 'eyes_open', 'mouth_m3'],
          B + ['head_sip'], ['rest_l', 'pose_fish'] + G[1:] + ['head_angry'], ['rest_l', 'pose_rope'] + G[1:] + ['head_q1'], B + ['head_side', 'pose_pour']]
S = Image.new('RGBA', (W * len(combos), H))
for i, c in enumerate(combos): S.paste(comp(c), (i * W, 0))
S.save(PREV); print(AW, AH, b.tell())
