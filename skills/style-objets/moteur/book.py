# pages de livre facon manga : images g/<seconde>.jpg extraites de l'episode -> a/pg*.png (adapter A, B, C)
import numpy as np
from PIL import Image,ImageOps,ImageEnhance,ImageDraw
g=lambda t:Image.open(f"g/{t}.jpg").convert("RGB")
def page(rows,out,side,color=None):
    W,H=900,1240; p=Image.new("RGB",(W,H),(236,234,228)); y=50; hs=[r[0] for r in rows]; tot=H-100-14*(len(rows)-1)
    for h,cells in rows:
        hh=int(tot*h/sum(hs)); x=50; ww=W-100-14*(len(cells)-1); s=sum(c[1] for c in cells)
        for t,w,cx in cells:
            cw=int(ww*w/s); im=g(t); k=max(cw/im.width,hh/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); X=int(np.clip(im.width*cx-cw/2,0,im.width-cw)); Y=(im.height-hh)//2; im=im.crop((X,Y,X+cw,Y+hh))
            if color!=t: im=ImageEnhance.Contrast(ImageOps.autocontrast(im.convert("L"),cutoff=1)).enhance(1.25).convert("RGB")
            p.paste(im,(x,y)); ImageDraw.Draw(p).rectangle([x,y,x+cw,y+hh],outline=(15,15,15),width=5); x+=cw+14
        y+=hh+14
    a=np.asarray(p).astype("f4"); u=np.linspace(0,1,W); d=u if side=="l" else 1-u   # d=1 au pli
    sh=(1-.62*np.clip((d-.8)/.2,0,1)**1.6)*(1-.10*np.clip((.12-d)/.12,0,1)); sh=sh*(1+.05*np.sin(d*3.1)); a*=sh[None,:,None]; a*=np.linspace(1.0,.9,H)[:,None,None]
    o=np.zeros((H+60,W,4),"u1")
    for x in range(W):
        o0=int(60*np.clip((d[x]-.45)/.55,0,1)**2.2*1.0+10*(1-d[x])); o[o0:o0+H,x,:3]=np.clip(a[:,x],0,255); o[o0:o0+H,x,3]=255
    Image.fromarray(o).save(out)
A=[(1,[(604.8,1,.5),(602,1,.5)]),(1.25,[(606.8,1.7,.5),(612.2,1,.5)]),(1,[(481.5,1,.5),(657.5,1,.5)])]
B=[(1.0,[(380.6,1,.5),(651,1.2,.5)]),(1.55,[(616.6,1,.55)]),(.95,[(397.5,1.4,.5),(1243,1,.65)])]
C=[(1.1,[(645,1,.5)]),(1,[(1289,1,.35),(1300,1,.4)]),(1,[(612.2,1,.5)])]
page(A,"a/pg1.png","l"); page(B,"a/pg2.png","r"); page(B,"a/pg2c.png","r",616.6); page(C,"a/pg0.png","r"); page([(1,[(612.2,1,.5)]),(1,[(481.5,1,.5),(651,1,.5)])],"a/pgv.png","l")
