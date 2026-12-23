#!/bin/sh
# tuning look: map, statistics and one small globe
cargo build --release 2>&1 | grep -E "^error" -A9 | head -30; $B map --out $W/c192 --land $W/land4k.f32 2>/dev/null&& python3 mapview.py $W/c192/map.f32 1200 $W/map.png 1; ./draw.sh g1 .04 0 --lon ${1:--100} --lat ${2:-8} --alt 25000 --fov 31 --el 55 --az 250 --pages 11000:4400 --scale .625 --spp 2 2>/dev/null; python3 -c "
from PIL import Image; a=Image.open('$W/map.png').resize((1600,800)); b=Image.open('$W/g1.png'); c=Image.new('RGB',(1600,1800)); c.paste(a.convert('RGB'),(0,0)); c.paste(b,(300,800)); c.save('$W/c.png')"
