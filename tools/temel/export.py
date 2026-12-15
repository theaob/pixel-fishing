import numpy as np, json, os
from PIL import Image
from sklearn.cluster import KMeans
SRC='/mnt/user-data/uploads/ad5e4db0-image.png'
OUT='/home/claude/sheet/out'; os.makedirs(OUT+'/parts',exist_ok=True)
im=np.array(Image.open(SRC).convert('RGB')); fg=np.load('fg.npy')
# palette from character pixels (exclude scene portrait on the left & labels)
mask=fg.copy(); mask[:,:640]=False
labels=[(634,51,219,44),(1126,51,212,44),(659,534,263,44),(1124,535,249,43),(20,749,213,41),(704,749,147,41),(1204,749,151,41)]
for x,y,w,h in labels: mask[y:y+h,x:x+w]=False
px=im[mask].reshape(-1,3).astype(float)
rng=np.random.default_rng(0); sample=px[rng.choice(len(px),60000,replace=False)]
km=KMeans(32,n_init=4,random_state=0).fit(sample)
pal=km.cluster_centers_.round().astype(int)
lum=pal@[0.3,0.59,0.11]
# sort by hue family then luminance
import colorsys
def key(c):
    h,l,s=colorsys.rgb_to_hls(*(c/255)); return (round(h*8) if s>0.15 else -1, l)
pal=np.array(sorted(pal,key=key))
hexes=['#%02x%02x%02x'%tuple(c) for c in pal]
json.dump(hexes,open(OUT+'/temel_palette.json','w'),indent=1)
sw=Image.new('RGB',(8*48,4*48))
for i,c in enumerate(pal):
    sw.paste(tuple(int(v) for v in c),((i%8)*48,(i//8)*48,(i%8)*48+48,(i//8)*48+48))
sw.save(OUT+'/temel_palette.png')
def quant(rgba):
    rgb=rgba[...,:3].reshape(-1,3).astype(int)
    d=((rgb[:,None,:]-pal[None])**2).sum(-1); q=pal[d.argmin(1)].reshape(rgba.shape[0],rgba.shape[1],3)
    a=(rgba[...,3]>127).astype(np.uint8)*255
    return np.dstack([q.astype(np.uint8),a])
# parts
parts={'head_base':(647,124,262,354),'tea_1':(1029,616,74,112),'tea_2':(1125,618,76,109),'tea_3':(1237,612,82,125),'tea_4':(1340,612,73,111),'tea_5':(1441,597,68,109),
 'brows_1':(650,616,78,28),'brows_2':(745,616,75,30),'brows_3':(839,616,64,34),'brows_4':(922,616,66,35),
 'eyes_1':(654,642,68,40),'eyes_2':(748,643,67,39),'eyes_3':(840,641,63,43),'eyes_4':(926,642,63,44),
 'arm_point':(20,840,226,128),'arm_rest_and_tea':(259,840,305,115),'body_sweater':(575,808,282,163),'body_vest':(858,808,117,163),'head_angles':(1011,811,521,178),
 'mouth_ref_1':(923,107,173,184),'mouth_ref_2':(1122,108,168,183),'mouth_ref_3':(1314,107,169,185),'mouth_ref_4':(928,305,173,185),'mouth_ref_5':(1125,305,170,185),'mouth_ref_6':(1317,305,168,185)}
for n,(x,y,w,h) in parts.items():
    sl=(slice(y-2,y+h+2),slice(x-2,x+w+2))
    rgba=np.dstack([im[sl],(fg[sl]*255).astype(np.uint8)])
    Image.fromarray(quant(rgba)).save(f'{OUT}/parts/{n}.png')
Image.fromarray(im[8:720,0:638]).save(OUT+'/parts/scene_portrait.png')
# talking frames: order by openness
F=np.load('comp.npy'); order=[0,1,4,5,2,3]
Q=[quant(F[k]) for k in order]
S=F.shape[1]
sheet=Image.new('RGBA',(S*6,S))
for i,q in enumerate(Q): sheet.paste(Image.fromarray(q),(i*S,0))
sheet.save(OUT+'/temel_talk_sheet.png')
np.save('Q.npy',np.stack(Q))
print(hexes)
