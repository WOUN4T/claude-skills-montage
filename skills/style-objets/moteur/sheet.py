# python sheet.py images/ planche.jpg : planche contact
import glob,sys
from PIL import Image,ImageDraw
f=sorted(glob.glob(sys.argv[1]+"/*.jpg")); n=14; o=Image.new("RGB",(n*180,((len(f)+n-1)//n)*320))
for i,p in enumerate(f): o.paste(Image.open(p).resize((180,320)),(i%n*180,i//n*320)); ImageDraw.Draw(o).text((i%n*180+4,i//n*320+4),f"{int(p[-9:-4])/30:.2f}",fill="yellow")
o.save(sys.argv[2] if len(sys.argv)>2 else "planche.jpg")
