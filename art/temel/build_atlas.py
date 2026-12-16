# Packs the Temel parts used by the prototype into one atlas + frame map.
# Usage: python3 cut_parts.py temel_sheet.png parts && python3 build_atlas.py parts temel_atlas ../../prototype/index.html
import sys, json, numpy as np
from PIL import Image
parts, out = sys.argv[1], sys.argv[2]
P = lambda n: Image.open(f'{parts}/{n}.png').convert('RGBA')
frames = {}
for n in ['head_side', 'head_front', 'head_happy', 'head_surprised', 'head_angry', 'head_sip', 'head_sip_wink',
          'body_shirt', 'body_boot_l', 'body_boot_r', 'arm_point', 'body_sleeve_l', 'arm_tea', 'body_vest', 'prop_bucket', 'arm_rest']:
    frames[n] = P(n)
tr = P('body_trousers'); w = tr.width
a = np.array(tr)
# split the trousers into two legs at the crotch column (lowest-alpha column in the middle third)
col = (a[a.shape[0] // 2:, :, 3] > 100).sum(0); mid = w // 3 + int(np.argmin(col[w // 3: 2 * w // 3]))
frames['leg_l'] = tr.crop((0, 0, mid + 1, tr.height)); frames['leg_r'] = tr.crop((mid, 0, w, tr.height))
# standing outfit for the boat: trousers + boots + shirt + vest, no head and no right arm
S = Image.new('RGBA', (120, 210), (0, 0, 0, 0))
cx = 60
sh, ve, bl, br = P('body_shirt'), P('body_vest'), P('body_boot_l'), P('body_boot_r')
ty = sh.height - 22
S.alpha_composite(bl, (cx - 30, ty + tr.height - 22)); S.alpha_composite(br, (cx - 2, ty + tr.height - 22))
S.alpha_composite(tr, (cx - tr.width // 2, ty))
S.alpha_composite(sh, (cx - sh.width // 2, 0))
S.alpha_composite(ve.resize((int(ve.width * 0.92), int(ve.height * 0.92))), (cx - int(ve.width * 0.46), 0))
bb = S.getbbox(); frames['stand'] = S.crop(bb)
# shelf pack
items = sorted(frames.items(), key=lambda kv: -kv[1].height)
W = 512; x = y = sh_h = 0; pos = {}
for n, im in items:
    if x + im.width + 2 > W: x = 0; y += sh_h + 2; sh_h = 0
    pos[n] = (x, y, im.width, im.height); x += im.width + 2; sh_h = max(sh_h, im.height)
H = y + sh_h; H2 = 1 << (H - 1).bit_length()
atlas = Image.new('RGBA', (W, H2), (0, 0, 0, 0))
for n, im in frames.items(): atlas.alpha_composite(im, pos[n][:2])
# bleed colour into transparent pixels so mipmaps don't fringe dark
arr = np.array(atlas); a0 = arr[..., 3] == 0; arr[a0, :3] = 0
atlas = Image.fromarray(arr)
atlas.save(out + '.webp', quality=90, method=6)
meta = {'w': W, 'h': H2, 'f': pos}
json.dump(meta, open(out + '.json', 'w'), separators=(',', ':'))
# inline it into the single-file prototype
if len(sys.argv) > 3:
    import base64, re
    html_p = sys.argv[3]; html = open(html_p, encoding='utf8').read()
    b64 = base64.b64encode(open(out + '.webp', 'rb').read()).decode()
    line = f"const TEMEL_ATLAS = 'data:image/webp;base64,{b64}';\nconst TEMEL_FRAMES = {json.dumps(meta, separators=(',', ':'))};"
    html, n = re.subn(r"const TEMEL_ATLAS = '[^']*';\nconst TEMEL_FRAMES = [^\n]*;", lambda m: line, html)
    assert n == 1, 'TEMEL_ATLAS placeholder not found'
    open(html_p, 'w', encoding='utf8').write(html)
print(W, H2, len(pos))
