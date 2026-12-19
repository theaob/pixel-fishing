# Story portrait atlas from Onur's layered pixel sheet (v3).
# Usage: story_atlas.py <parts dir> <out.json> <preview.png>
import sys, os, json, base64, io, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import face_layers as FL
P, OUT, PREV = sys.argv[1:4]; FL.P = P
L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
def rig(im, anchor, angle, flip=False):
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); anchor = (im.width - 1 - anchor[0], anchor[1])
    R = max(im.size) * 2 + 4; c = Image.new('RGBA', (R, R)); c.alpha_composite(im, (R // 2 - anchor[0], R // 2 - anchor[1]))
    c = c.rotate(angle, resample=Image.NEAREST, center=(R // 2, R // 2)); bb = c.getbbox()
    return c.crop(bb), (bb[0] - R // 2, bb[1] - R // 2)
W, H = 320, 280
TX, TY = 70, 132            # torso top-left in portrait space
HX, HY = TX + 1, TY - 122   # head top-left
layers = {}
def put(n, im, x, y): bb = im.getbbox(); layers[n] = (im.crop(bb), int(x + bb[0]), int(y + bb[1]))
def put_rig(n, part, anchor, ang, flip, at):
    im, off = rig(part if isinstance(part, Image.Image) else L(part), anchor, ang, flip); put(n, im, TX + at[0] + off[0], TY + at[1] + off[1])
# torso, with and without its right sleeve (a gesture arm replaces it)
t = np.array(L('body_vest')); yy, xx = np.mgrid[:t.shape[0], :t.shape[1]]
put('torso', Image.fromarray(t), TX, TY)
t2 = t.copy(); t2[(xx > 104) & (yy > 22), 3] = 0; put('torso_cut', Image.fromarray(t2), TX, TY)
# resting hands: the forearm and hand below the cuff of the hanging arms, cuff pixels removed
def hand(n):
    a = np.array(L(n))[78:]; r, g, bl = [a[..., i].astype(int) for i in range(3)]
    keep = ((r > 120) & (r > bl + 40)) | (a[..., :3].max(-1) < 70)   # skin and outline only
    a[~keep, 3] = 0; lab, k = ndi.label(a[..., 3] > 0)
    if k > 1: sz = ndi.sum(np.ones_like(lab), lab, range(1, k + 1)); a[lab != 1 + int(np.argmax(sz)), 3] = 0
    return Image.fromarray(a)
put_rig('hand_l', hand('body_arm_l'), (20, 4), 0, False, (10, 90))
put_rig('hand_r', hand('body_arm_r2'), (20, 4), 0, False, (116, 90))
# gesture arms from the right shoulder
put_rig('pose_point', 'arm_point', (10, 30), 0, False, (96, 22))
put_rig('pose_tea', 'arm_tea', (14, 22), 0, False, (96, 22))
wave = Image.new('RGBA', (260, 260)); a1, o1 = rig(L('arm_straight'), (12, 14), 90); wave.alpha_composite(a1, (100 + o1[0], 160 + o1[1]))
h1, o2 = rig(L('arm_hand_open'), (40, 80), 0); wave.alpha_composite(h1, (100 + 50 + o2[0], 160 - 76 + o2[1]))
put('pose_wave', wave, TX + 100 - 100, TY + 26 - 160)
put_rig('pose_sip', 'tea_hand', (34, 30), 15, False, (82, -30))
# face: faceless head + eye frames + mouth frames + nose on top
V = FL.build()
put('face', V['base'], HX, HY); put('nose', V['nose'], HX, HY)
for n, im in V['eyes'].items(): put('eyes_' + n, im, HX, HY)
for n, im in V['mouths'].items(): put('mouth_' + n, im, HX, HY)
# whole heads, lined up with the front head by the cap (top third)
base = np.array(L('head_front')).astype(float)
def cap_fit(h):
    B = np.array(h).astype(float); ch = int(base.shape[0] * 0.33); best = None
    for dy in range(-12, 13):
        for dx in range(-20, 21):
            ys, xs = max(0, dy), max(0, dx); a = base[ys:ch, xs:min(base.shape[1], B.shape[1] + dx)]; b = B[ys - dy:ch - dy, xs - dx:xs - dx + a.shape[1]]
            if b.shape != a.shape or a.size == 0: continue
            m = (a[..., 3] > 200) | (b[..., 3] > 200); d = np.abs(a - b).mean(-1)[m].mean()
            if best is None or d < best[0]: best = (d, dx, dy)
    return best[1:]
for n in ['expr_smile', 'expr_laugh', 'expr_surprised', 'expr_worried', 'expr_content', 'expr_angry', 'head_q1', 'head_q2', 'head_side', 'head_back']:
    h = L(n); dx, dy = cap_fit(h); put(n, h, HX + dx, HY + dy)
# boat frames for the background
for i in range(1, 7): b = L(f'boat_b{i}'); layers[f'boat_{i}'] = (b, 0, 0)
# pack
items = sorted(layers.items(), key=lambda kv: -kv[1][0].height)
AW = 1024; x = y = rowh = 0; f = {}
for n, (im, dx, dy) in items:
    if x + im.width + 2 > AW: x = 0; y += rowh + 2; rowh = 0
    f[n] = [x, y, im.width, im.height, dx, dy]; x += im.width + 2; rowh = max(rowh, im.height)
atlas = Image.new('RGBA', (AW, y + rowh))
for n, (im, dx, dy) in layers.items(): atlas.alpha_composite(im, tuple(f[n][:2]))
b = io.BytesIO(); atlas.save(b, 'WEBP', lossless=True, method=6)
json.dump({'atlas': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), 'w': W, 'h': H, 'f': f}, open(OUT, 'w'), separators=(',', ':'))
def comp(ns):
    c = Image.new('RGBA', (W, H), (60, 120, 140, 255))
    for n in ns: im, dx, dy = layers[n]; c.alpha_composite(im, (dx, dy))
    return c
F = lambda e, m: ['face', 'eyes_' + e, 'mouth_' + m, 'nose']
combos = [['hand_l', 'hand_r', 'torso'] + F('open', 'm0'), ['hand_l', 'torso_cut', 'pose_wave'] + F('open', 'm4'), ['hand_l', 'torso_cut', 'pose_point'] + F('right', 'm2'),
          ['hand_l', 'torso_cut', 'pose_tea'] + F('open', 'm1'), ['hand_l', 'torso_cut'] + F('sleepy', 'm0') + ['pose_sip'],
          ['hand_l', 'hand_r', 'torso', 'expr_laugh'], ['hand_l', 'hand_r', 'torso', 'expr_angry'], ['hand_l', 'hand_r', 'torso', 'head_q1'], ['hand_l', 'hand_r', 'torso', 'head_side']]
S = Image.new('RGBA', (W * len(combos), H))
for i, c in enumerate(combos): S.paste(comp(c), (i * W, 0))
S.save(PREV); print(atlas.size, b.tell())
