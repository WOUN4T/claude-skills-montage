import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as g
r=np.random.default_rng(5);H,Wd=1080,1920
n=g(r.normal(size=(H,Wd)),70);n=(n-n.min())/(n.max()-n.min());gy,gx=np.gradient(n);s=np.hypot(gx,gy)+1e-5
q=n*13;d=np.abs(q-np.round(q))/(s*13);l=np.clip(1.5-d,0,1)*.55
y,x=np.mgrid[0:H,0:Wd];v=1-.55*np.clip(np.hypot((x-960)/1100,(y-540)/700),0,1.2)**2
b=np.array([15,25,37])*v[...,None]+l[...,None]*np.array([16,22,30])*v[...,None]+r.normal(size=(H,Wd,1))*.8
Image.fromarray(np.clip(b,0,255).astype("u1")).save("fond.png")
