import numpy as np
from PIL import Image
A=np.load('aligned.npy'); S=A.shape[1]
yy,xx=np.mgrid[0:S,0:S]
def make(cx,cy,rx,ry):
    m=((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1
    out=[A[0].copy()]
    for k in range(1,6):
        f=A[0].copy(); pass
        f[m]=A[k][m]
        out.append(f)
    return out
fr=make(152,146,50,27)
row=Image.new('RGBA',(S*6,S),(40,70,100,255))
for i,a in enumerate(fr): row.alpha_composite(Image.fromarray(a),(i*S,0))
row.crop((0,60,S*6,S)).resize((S*6*2//1,(S-60)*2),Image.NEAREST).save('comp.png')
np.save('comp.npy',np.stack(fr))
