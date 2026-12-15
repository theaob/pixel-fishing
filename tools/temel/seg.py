import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H,W,_=im.shape
mx=im.max(-1); mn=im.min(-1)
bgc=(mn>195)&((mx-mn)<22)          # checker candidates: light, unsaturated
lab,n=ndi.label(bgc)
edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
# also any big light region counts as background (checker between items)
sizes=ndi.sum(np.ones_like(lab),lab,range(1,n+1))
bg=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>3000 or (i+1) in edge])
fg=~bg
fg=ndi.binary_opening(fg,iterations=1)
np.save('fg.npy',fg)
cl,cn=ndi.label(ndi.binary_dilation(fg,iterations=3))
objs=ndi.find_objects(cl)
out=[]
for i,sl in enumerate(objs):
    h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
    area=(cl[sl]==i+1).sum()
    if area<400: continue
    out.append((sl[1].start,sl[0].start,w,h,area))
for o in sorted(out,key=lambda o:(o[1]//80,o[0])): print(o)
Image.fromarray((fg*255).astype(np.uint8)).save('fg.png')
