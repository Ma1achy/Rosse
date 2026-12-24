#!/bin/sh
# look.sh RECORD OUT.png [body keys]: front, side and three quarter view of a figure, grey.
cd "$(dirname "$0")/.."; r=$1; o=$2; shift 2; ./shared/body/target/release/body people/$r.body shot=out/t1.png,front,all,1.05,skin,640x760 shot=out/t2.png,side,all,1.05,skin,640x760 shot=out/t3.png,40:10,all,1.05,skin,640x760 shot=out/t4.png,20:6,face,.5,skin,640x760 "$@" > out/look.txt; python3 -c "
from PIL import Image
a=[Image.open(f'out/t{i}.png') for i in (1,2,3,4)]; s=Image.new('RGB',(2560,760)); [s.paste(x,(i*640,0)) for i,x in enumerate(a)]; s.save('$o')"
