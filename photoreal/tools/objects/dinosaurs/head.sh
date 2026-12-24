#!/bin/sh
# head.sh RECORD TALL: the head larger, from four sides, out/RECORD-head.png
cd "$(dirname "$0")"; n=$1; o=out/$n; ../body/target/release/body ${DIR:-records}/$n.body fine=${FINE:-1.2} far=${FAR:-30} shot=$o-a.png,left,head,$2,skin,800x600 shot=$o-b.png,-50:14,head,$2,skin,800x600 shot=$o-c.png,front,head,$2,skin,800x600 shot=$o-d.png,top,head,$2,skin,800x600 > /dev/null
python3 -c "
from PIL import Image
S=Image.new('RGB',(1600,1200))
for i,k in enumerate('abcd'): S.paste(Image.open('$o-%s.png'%k),(800*(i%2),600*(i//2)))
S.save('$o-head.png')"
