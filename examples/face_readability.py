import sys, numpy as np
from PIL import Image
SKIN=(245,201,155)
def lum(a): return (0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])/255
def metric(path):
    im=Image.open(path).convert("RGBA")
    bg=Image.new("RGBA",im.size,SKIN+(255,)); bg.alpha_composite(im)
    s=np.array(bg.resize((64,64),Image.LANCZOS).convert("RGB")).astype(float)
    sk=lum(np.array(SKIN,float)[None,None,:])[0,0]
    L=lum(s); d=sk-L
    def band(y0,y1): r=d[int(y0/8):int(y1/8)+1]; return int((r>0.25).sum())
    return band(165,240), band(370,430)   # brow rows, mouth rows (px with dL>0.25 at 64px)
for p in sys.argv[1:]:
    print(p.split('/')[-1], *metric(p))
