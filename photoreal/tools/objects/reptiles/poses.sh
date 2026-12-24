#!/bin/sh
# poses.sh SHOT "keys" EXE: eight poses on one sheet, out/poses-SHOT.png
cd "$(dirname "$0")"; X=${3:-./target/release/reptiles}; for k in 0 1 2 3 4 5 6 7; do $X $1 out/po-$1-$k.raw act=$k size=800,530 spp=18 bounces=3 dx=.2 $2 > out/po.log 2>&1; python3 ../cinematic-light/develop.py out/po-$1-$k.raw out/po-$1-$k.png > /dev/null; done
python3 -c "
from PIL import Image
S=Image.new('RGB',(3200,1060))
for k in range(8): S.paste(Image.open(f'out/po-$1-{k}.png'),(800*(k%4),530*(k//4)))
S.save('out/poses-$1.png')"
