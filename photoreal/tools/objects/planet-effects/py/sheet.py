import sys
from PIL import Image
# py_sheet.py OUT COLS WIDTH files...
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
ims=[i.resize((w,i.height*w//i.width),Image.LANCZOS) for i in ims]; h=max(i.height for i in ims); r=-(-len(ims)//c); s=Image.new('RGB',(w*c,h*r))
for k,i in enumerate(ims): s.paste(i,(k%c*w,k//c*h))
s.save(o)
