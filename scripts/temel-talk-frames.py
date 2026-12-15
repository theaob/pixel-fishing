# Builds the talking-mouth frames for the start screen from art/temel_source.png.
# Usage: python3 scripts/temel-talk-frames.py art/temel_source.png
# Writes prototype/assets/temel.webp and the 4-frame mouth sheet prototype/assets/temel_talk.webp.
import sys
from PIL import Image, ImageDraw
src=sys.argv[1]
im=Image.open(src).convert('RGB')
P=9  # logical pixel size
def block_ellipse(base,cx,cy,rx,ry,fill,tilt=0.12):
    d=ImageDraw.Draw(base)
    for gy in range(int((cy-ry-P*2)//P),int((cy+ry+P*2)//P)+1):
        for gx in range(int((cx-rx-P)//P),int((cx+rx+P)//P)+1):
            x=gx*P+P/2; y=gy*P+P/2
            yy=y-cy+(x-cx)*tilt
            if ((x-cx)/rx)**2+(yy/ry)**2<=1:
                d.rectangle([gx*P,gy*P,gx*P+P-1,gy*P+P-1],fill=fill)
def frame(level):
    f=im.copy()
    if level==0: return f
    cx,cy=772,484
    rx=[0,36,44,50][level]; ry=[0,13,20,27][level]
    block_ellipse(f,cx,cy+5,rx+5,ry+6,(234,138,92),tilt=-0.18)   # lower lip highlight
    block_ellipse(f,cx,cy+1,rx+4,ry+3,(70,24,18),tilt=-0.18)     # outline
    block_ellipse(f,cx,cy,rx,ry,(38,10,10),tilt=-0.18)           # inside
    if level>=2: block_ellipse(f,cx+6,cy+ry-3,rx*0.62,ry*0.4,(168,58,48),tilt=-0.18)  # tongue
    # redraw mustache on top from original so it overlaps the mouth
    m=im.crop((650,420,880,492)); mask=Image.new('L',m.size,0)
    px=m.load(); mk=mask.load()
    for y in range(m.size[1]):
        for x in range(m.size[0]):
            r,g,b=px[x,y]
            if r<140 and g<90: mk[x,y]=255
    f.paste(m,(650,420),mask)
    return f
frames=[frame(i).resize((880,704),Image.LANCZOS) for i in range(4)]
box=(406,262,554,334); w,h=box[2]-box[0],box[3]-box[1]  # must match .heroMouth in prototype/index.html
sheet=Image.new('RGB',(w,h*4))
for i,f in enumerate(frames): sheet.paste(f.crop(box),(0,i*h))
sheet.save('prototype/assets/temel_talk.webp','WEBP',lossless=True)
frames[0].save('prototype/assets/temel.webp','WEBP',quality=86,method=6)
