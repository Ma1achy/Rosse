#!/bin/sh
# look.sh RECORD [key=value ...]: grey views of one body on one sheet, out/RECORD-grey.png
cd "$(dirname "$0")"; mkdir -p out; n=$1; shift; o=out/$n
../body/target/release/body ${DIR:-records}/$n.body fine=${FINE:-1.5} shot=$o-a.png,side,all,0,skin,1500x760 shot=$o-b.png,front,all,0,skin,560x700 shot=$o-c.png,top,all,0,skin,1500x500 shot=$o-d.png,${VIEW:-40:12},all,0,skin,940x700 shot=$o-e.png,left,head,${HEAD:-0},skin,750x560 shot=$o-f.png,-50:12,head,${HEAD:-0},skin,750x560 "$@" || exit 1
python3 - $o <<'P'
import sys; from PIL import Image
o=sys.argv[1]; S=Image.new('RGB',(1500,2520),'white')
for k,x,y in [('a',0,0),('c',0,760),('b',0,1260),('d',560,1260),('e',0,1960),('f',750,1960)]: S.paste(Image.open(f'{o}-{k}.png'),(x,y))
S.save(o+'-grey.png')
P
