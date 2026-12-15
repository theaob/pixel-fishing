import numpy as np
from PIL import Image
SRC='/mnt/user-data/uploads/ad5e4db0-image.png'
im=Image.open(SRC).convert('RGB'); fg=Image.fromarray((np.load('fg.npy')*255).astype(np.uint8))
boxes=[(923,107,173,184),(1122,108,168,183),(1314,107,169,185),(928,305,173,185),(1125,305,170,185),(1317,305,168,185)]
pad=8; S=200
tiles=[]
for x,y,w,h in boxes:
    b=(x-pad,y-pad,x-pad+S,y-pad+S)
    t=im.crop(b); a=fg.crop(b)
    tiles.append(np.dstack([np.array(t),np.array(a)]))
def score(a,b,reg):
    y0,y1,x0,x1=reg
    A=a[y0:y1,x0:x1,:3].astype(float); B=b[y0:y1,x0:x1,:3].astype(float)
    return np.abs(A-B).mean()
base=tiles[0]
reg=(15,110,20,180)  # beanie + eyes + nose
aligned=[base]
for t in tiles[1:]:
    best=None
    for sc in np.linspace(0.96,1.04,9):
        timg=Image.fromarray(t).resize((round(S*sc),round(S*sc)),Image.NEAREST)
        T=np.array(timg)
        for dy in range(-8,9):
            for dx in range(-8,9):
                C=np.zeros_like(base)
                # place T shifted
                ys,xs=max(0,dy),max(0,dx)
                yt,xt=max(0,-dy),max(0,-dx)
                hh=min(S-ys,T.shape[0]-yt); ww=min(S-xs,T.shape[1]-xt)
                C[ys:ys+hh,xs:xs+ww]=T[yt:yt+hh,xt:xt+ww]
                s=score(base,C,reg)
                if best is None or s<best[0]: best=(s,sc,dy,dx,C)
    print(best[:4]); aligned.append(best[4])
np.save('aligned.npy',np.stack(aligned))
row=Image.new('RGBA',(S*6,S),(255,0,255,255))
for i,a in enumerate(aligned): row.alpha_composite(Image.fromarray(a),(i*S,0))
row.save('aligned.png')
