import numpy as np,onnxruntime as o
from scipy.ndimage import binary_fill_holes as fh,label
from PIL import Image,ImageFilter,ImageDraw
g=o.InferenceSession("isnet-general-use.onnx",providers=["CPUExecutionProvider"])
J=dict(noo=(232,(520,0,1360,1080)),noo2=(304,None),noo3=(61,(300,0,1100,1080)),noo4=(299,(400,50,1000,720)),plagg=(3085,(750,0,1650,1080)),plagg2=(3725,None),plagg3=(3706,(512,0,1024,768)),plagg4=(2980,(250,0,900,1080)),tikki=(3716,None),trixx=(3717,None),wayzz=(3726,None),pollen=(3727,None),duusu=(3718,(250,0,1000,1080)),fluff=(3720,(100,0,800,1080)),broche=(312,None),broche2=(311,None))
S=Image.new("RGB",(8*200,2*200),(0,120,0))
for i,(k,(n,b)) in enumerate(J.items()):
    im=Image.open(f"free/w{n}.jpg").convert("RGB");im=im.crop(b) if b else im
    x=np.asarray(im.resize((1024,1024))).astype("f4")/255-.5
    y=g.run(None,{g.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];y=(y-y.min())/(y.max()-y.min());y=np.clip((y-.35)/.4,0,1)
    h=fh(y>.5);y=np.where(h&(y<1),np.maximum(y,h*1.),y);L,c=label(y>.3)
    if c>1:q=np.bincount(L.ravel());q[0]=0;y=y*(L==q.argmax())
    a=Image.fromarray((y*255).astype("u1")).resize(im.size).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1));im.putalpha(a);im=im.crop(a.point(lambda v:255*(v>60)).getbbox());im.thumbnail((900,900));im.save(f"cut/{k}.png")
    t=im.copy();t.thumbnail((195,195));S.paste(t,(i%8*200,i//8*200),t);ImageDraw.Draw(S).text((i%8*200,i//8*200),k)
S.save("c.jpg")
