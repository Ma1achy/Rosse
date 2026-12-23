"""sheet.py OUT.jpg CELL COLUMNS A.png B.png ...: contact sheet."""
import sys
from PIL import Image,ImageDraw
o,c,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f=sys.argv[4:]
s=Image.new('RGB',(c*k,c*((len(f)+k-1)//k)));d=ImageDraw.Draw(s)
for i,p in enumerate(f):
    x,y=c*(i%k),c*(i//k)
    try: s.paste(Image.open(p).resize((c,c),Image.LANCZOS),(x,y))
    except Exception: pass
    d.text((x+4,y+3),'/'.join(p.split('/')[-2:]).replace('.png',''),fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
s.save(o,quality=93)
