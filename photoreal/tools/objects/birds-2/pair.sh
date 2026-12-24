#!/bin/sh
# pair.sh A B [options]: two birds side by side, quick
d=$(dirname "$0"); a=$1; b=$2; shift 2; on() { case $1 in mallard|duck) echo water;; heron) echo ground;; *) echo twig;; esac; }
"$d/shot.sh" $a p1 on=$(on $a) w=1300 h=1000 spp=9 "$@" >/dev/null 2>"$d/out/e1" & "$d/shot.sh" $b p2 on=$(on $b) w=1300 h=1000 spp=9 "$@" >/dev/null 2>"$d/out/e2"; wait; cat "$d/out/e1" "$d/out/e2" | grep -E "panic|rror"
python3 -c "
from PIL import Image
import sys
d=sys.argv[1]; W=Image.new('RGB',(2600,1000))
for i,k in enumerate(('p1','p2')): W.paste(Image.open(f'{d}/out/{k}.png'),(i*1300,0))
W.save(d+'/out/s.png')" "$d"
