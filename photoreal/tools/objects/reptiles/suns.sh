#!/bin/sh
# suns.sh SHOT "scene keys": six low suns, small, on one sheet out/suns-SHOT.png
cd "$(dirname "$0")"; ./shots.sh $1 out/v7 "$2 size=640,420 spp=14 clean=0" "" > out/suns.log 2>&1; python3 -c "
from PIL import Image
S=Image.new('RGB',(1920,840))
for i in range(6): S.paste(Image.open(f'out/p{i}.png'),(640*(i%3),420*(i//3)))
S.save('out/suns-$1.png')"
