#!/bin/sh
# sheet.sh NAME [options]: all six birds with the same options, one sheet in out/NAME.png
d=$(dirname "$0"); n=$1; shift
for k in robin kingfisher mallard duck owl heron; do on=twig; case $k in mallard|duck) on=water;; heron) on=ground;; esac
"$d/shot.sh" $k $n-$k on=$on w=${W:-900} h=${H:-700} spp=${SPP:-16} "$@" 2>&1 | grep -E "feathers|panic|rror"; done
python3 - "$d/out/$n" <<'P'
import sys
from PIL import Image
n=sys.argv[1]; a=[Image.open(f'{n}-{k}.png') for k in ('robin','kingfisher','mallard','duck','owl','heron')]; w,h=a[0].size
s=Image.new('RGB',(3*w,2*h))
for i,x in enumerate(a): s.paste(x,(i%3*w,i//3*h))
s.save(n+'.png')
P
