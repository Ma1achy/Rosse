#!/bin/sh
# zoom.sh LON LAT SPAN OUT: a close map: brightness, and the four layers beside it
$B map --out $W/c192 --land $W/land4k.f32 --lon $1 --lat $2 --span $3 --w 1600 2>/dev/null; python3 gray.py $W/c192/map.f32 1600 $W/z.png $W/zl.png; python3 -c "
from PIL import Image; a=Image.open('$W/z.png'); b=Image.open('$W/zl.png').resize((1600,800),1); c=Image.new('L',(1600,1600)); c.paste(a,(0,0)); c.paste(b,(0,800)); c.save('$4')"
