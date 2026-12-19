# Layered face for sheet v3: a faceless head (eyes, brows, mustache painted out with skin), then
# eye frames, mouth frames and the head's own nose on top, all at head scale.
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
P = sys.argv[1] if __name__ == "__main__" else None   # callers set face_layers.P
L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
CFG = dict(eye_s=0.79, eye_xy=(36, 36), mouth_s=0.64, mouth_xy=(28, 77), nose_c=(65, 80), nose_r=(17, 17))
def build(cfg=CFG):
    head = L('head_front'); H = np.array(head).astype(float); h, w = H.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    ell = lambda cx, cy, rx, ry: ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    def scaled(n, s): im = L(n); return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    def at(im, xy):
        c = Image.new('RGBA', (w, h)); c.alpha_composite(im, (max(0, xy[0]), max(0, xy[1])), (max(0, -xy[0]), max(0, -xy[1]))); return c
    # nose: flood from its centre through non-outline pixels inside an ellipse, plus its outline
    lum = H[..., :3].mean(-1)
    inside = ell(*cfg['nose_c'], *cfg['nose_r']) & (lum > 60)
    lab, _ = ndi.label(inside); nose = lab == lab[cfg['nose_c'][1], cfg['nose_c'][0]]
    nose = ndi.binary_fill_holes(nose); nose = ndi.binary_dilation(nose, iterations=2) & ell(*cfg['nose_c'], cfg['nose_r'][0] + 3, cfg['nose_r'][1] + 3)
    # what to paint out: under every eye frame and mouth frame
    eyes = {n: at(scaled('eyes_' + n, cfg['eye_s']), cfg['eye_xy']) for n in ['open', 'right', 'left', 'half', 'sleepy', 'small', 'worried', 'angry', 'raised', 'wide']}
    mouths = {n: at(scaled('mouth_' + n, cfg['mouth_s']), cfg['mouth_xy']) for n in ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6']}
    old = np.zeros((h, w), bool)
    # the head's own eyes, brows and mustache: dark or white pixels in the face's eye and mouth bands
    dark = (lum < 100) | (H[..., :3].min(-1) > 200)
    band_e = (yy > 38) & (yy < 74) & (xx > 32) & (xx < 102)
    navy = H[..., 2] > H[..., 0] + 8   # cap and hair edges stay
    band_m = (yy > 74) & (yy < 112) & (xx > 26) & (xx < 106)
    face = ndi.binary_erosion(H[..., 3] > 0, iterations=6)
    old = ((band_e | band_m) & dark & face & ~nose & ~navy)
    old = ndi.binary_dilation(old, iterations=2) & face & ~nose
    base = H.copy()
    known = ~old & (H[..., 3] > 0)
    # inpaint: repeated normalised blur from known skin
    rgb = base[..., :3] * known[..., None]; wgt = known.astype(float)
    for _ in range(40):
        rgb2 = ndi.uniform_filter(rgb, size=(5, 5, 1)); w2 = ndi.uniform_filter(wgt, size=5)
        fill = old & (w2 > 1e-3)
        base[fill, :3] = rgb2[fill] / w2[fill, None]
        rgb = base[..., :3] * (known | fill)[..., None]; wgt = (known | fill).astype(float)
    nose_layer = H.copy(); nose_layer[~nose, 3] = 0
    return dict(head=head, base=Image.fromarray(base.astype(np.uint8)), nose=Image.fromarray(nose_layer.astype(np.uint8)), eyes=eyes, mouths=mouths, old=old, noseMask=nose)
if __name__ == '__main__':
    V = build()
    w, h = V['head'].size
    combos = [('open', 'm0'), ('open', 'm3'), ('right', 'm1'), ('half', 'm0'), ('worried', 'm2'), ('angry', 'm1'), ('wide', 'm4'), ('sleepy', 'm6')]
    tiles = [V['head'], V['base']]
    m = np.zeros((h, w, 4), np.uint8); m[..., 3] = 255; m[V['old']] = (255, 80, 80, 255); m[V['noseMask']] = (80, 255, 80, 255); tiles.append(Image.fromarray(m))
    for e, mo in combos:
        c = V['base'].copy(); c.alpha_composite(V['eyes'][e]); c.alpha_composite(V['mouths'][mo]); c.alpha_composite(V['nose']); tiles.append(c)
    S = Image.new('RGBA', ((w + 6) * len(tiles), h), (60, 120, 140, 255))
    for i, t in enumerate(tiles): S.alpha_composite(t, (i * (w + 6), 0))
    S.resize((S.width * 2, S.height * 2), Image.NEAREST).save(sys.argv[2])
