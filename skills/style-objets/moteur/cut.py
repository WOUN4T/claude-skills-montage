# python cut.py entree.jpg sortie.png [x0 y0 x1 y1] : detourage de personnage (gratuit, local). Preferer des images ou la tete n'est pas coupee.
import sys,os,urllib.request,numpy as np,onnxruntime as o
from PIL import Image,ImageFilter
m=os.path.expanduser("~/.u2net/isnet-anime.onnx")
if not os.path.exists(m):
    os.makedirs(os.path.dirname(m),exist_ok=True); urllib.request.urlretrieve("https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx",m)
s=o.InferenceSession(m,providers=["CPUExecutionProvider"])
im=Image.open(sys.argv[1]).convert("RGB")
if len(sys.argv)>6: im=im.crop([int(v) for v in sys.argv[3:7]])
x=np.asarray(im.resize((1024,1024))).astype("f4"); x=x/x.max()-np.array([.485,.456,.406])
y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype("f4")})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
im.putalpha(Image.fromarray((np.clip((y-.5)/.4,0,1)*255).astype("u1")).resize(im.size).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))); im.save(sys.argv[2])
