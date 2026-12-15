import numpy as np, json, base64, io
from PIL import Image
from scipy import ndimage as ndi
pal=np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in json.load(open('out/temel_palette.json'))])
Q=np.load('Q.npy')  # 6 talk frames 200x200 RGBA, ordered by openness
ang=np.array(Image.open('out/parts/head_angles.png'))
a=ang[...,3]>0
# clean checker leftovers: light unsaturated pixels near transparency
rgb=ang[...,:3].astype(int); sat=rgb.max(-1)-rgb.min(-1)
near=ndi.binary_dilation(~a,iterations=4)
bad=a&near&(sat<28)&(rgb.max(-1)>90)
ang[bad,3]=0
a=ang[...,3]>0
a=ndi.binary_opening(a,iterations=1); ang[...,3]=a*255
cnt=a.sum(0)
cuts=[0]
for g in (148,283,415):
    w=range(g-25,g+25); cuts.append(min(w,key=lambda x:cnt[x]))
cuts.append(a.shape[1]); print('cuts',cuts,[cnt[c] for c in cuts[1:-1]])
runs=list(zip(cuts[:-1],cuts[1:]))
heads=[]
for x0,x1 in runs:
    sub=ang[:,x0:x1].copy()
    lab,n=ndi.label(sub[...,3]>0); 
    if n>1:
        sz=ndi.sum(np.ones_like(lab),lab,range(1,n+1)); keep=1+int(np.argmax(sz)); sub[lab!=keep,3]=0
    xs_=np.where(sub[...,3].any(0))[0]; sub=sub[:,xs_[0]:xs_[-1]+1]
    ys=np.where(sub[...,3].any(1))[0]
    heads.append(sub[ys[0]:ys[-1]+1])
# tighten talk frames to common bbox
al=Q[...,3].any(0); ys=np.where(al.any(1))[0]; xs=np.where(al.any(0))[0]
T=Q[:,ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
th,tw=T.shape[1:3]; print('talk',tw,th)
# angle heads: scale to same height as talk frame, bottom aligned on a canvas of talk size
outs={}
def png64(arr):
    b=io.BytesIO(); Image.fromarray(arr).save(b,'PNG',optimize=True); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
sheet=Image.new('RGBA',(tw*6,th))
for i in range(6): sheet.paste(Image.fromarray(T[i]),(i*tw,0))
outs['talk']=png64(np.array(sheet))
names=['cheeky','looking','serious','peaceful']
angs=Image.new('RGBA',(tw*4,th))
for i,h in enumerate(heads):
    im=Image.fromarray(h); sc=th/im.size[1]*(0.97 if i<3 else 0.9)
    im=im.resize((round(im.size[0]*sc),round(im.size[1]*sc)),Image.NEAREST)
    angs.paste(im,(i*tw+(tw-im.size[0])//2,th-im.size[1]),im)
outs['angles']=png64(np.array(angs))
outs['w']=tw; outs['h']=th
# tea frames + extras
for n in ['tea_1','tea_2','tea_3','tea_4','tea_5']:
    outs[n]=png64(np.array(Image.open(f'out/parts/{n}.png')))
json.dump(outs,open('story_assets.json','w'))
angs.save('angles_sheet.png'); sheet.save('talk_sheet_tight.png')
print({k:len(v) for k,v in outs.items() if isinstance(v,str)})
