# Layered face v3: overlay regions are smooth ellipses around what changes (eyes / mouth+chin),
# feathered wide, colour-matched per frame to the head's skin around them.
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
def build(P, AL):
    L = lambda n: Image.open(f'{P}/{n}.png').convert('RGBA')
    al = json.load(open(AL)); ms, mx, my = al['mouth']; es, ex, ey = al['eyes']
    head = L('head_front'); HA = np.array(head).astype(float); Hh, Hw = HA.shape[:2]
    yy, xx = np.mgrid[:Hh, :Hw]
    def placed(im, s, x, y):
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        c = Image.new('RGBA', head.size); c.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y))); return np.array(c).astype(float)
    def ellipse(cx, cy, rx, ry, feather):
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        return np.clip((1 - d) * min(rx, ry) / feather + 0.5, 0, 1)
    def frames(prefix, names, s, x, y, trim=0):
        fr = {}
        for n in names:
            im = L(prefix + n)
            if trim: im = im.crop((trim, trim, im.width - trim, im.height - trim))
            fr[n] = placed(im, s, x + round(trim * s), y + round(trim * s))
        return fr
    def finish(fr, mask, allow_outside=False):
        ring = (mask > 0.05) & (mask < 0.6) & (HA[..., 3] > 200)
        out = {}
        for n, F in fr.items():
            ok = ring & (F[..., 3] > 200)
            off = (HA[ok][:, :3].mean(0) - F[ok][:, :3].mean(0)) if ok.sum() > 20 else 0
            rgb = np.clip(F[..., :3] + off * 0.8, 0, 255)
            a = mask * F[..., 3]
            if not allow_outside: a = a * (HA[..., 3] / 255)
            out[n] = Image.fromarray(np.dstack([rgb, a]).astype(np.uint8))
        return out
    mn = ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 'm_blow']
    MF = frames('mouth_', mn, ms, mx, my)
    en = ['open', 'down', 'side', 'closed', 'squint', 'worried', 'wide', 'closed2']
    EF = frames('eyes_', en, es, ex, ey, trim=3)
    def region(fr, names):
        u = np.zeros((Hh, Hw), bool)
        for n in names: u |= (np.abs(fr[n][..., :3] - fr[names[0]][..., :3]).max(-1) > 40) & (fr[n][..., 3] > 200)
        return ndi.binary_opening(u, iterations=1)
    return locals()
if __name__ == '__main__':
    V = build(sys.argv[1], sys.argv[2])
    head, MF, EF, ellipse, finish, region = V['head'], V['MF'], V['EF'], V['ellipse'], V['finish'], V['region']
    for nm, fr in (('mouth', MF), ('eyes', EF)):
        u = region(fr, list(fr)); ys, xs = np.where(u); print(nm, xs.min(), xs.max(), ys.min(), ys.max())
