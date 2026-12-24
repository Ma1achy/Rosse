#!/bin/sh
# sheet.sh OUT deer|wolf|horse: eight poses, each drawn alone on a bare floor, joined to one sheet
here=$(cd $(dirname "$0"); pwd); out=$1; k=$2; mkdir -p $out/$k; cd $here
case $k in deer) set -- "male=0 pose=deer-look" "male=0 go=0,6 graze=1" "male=0 go=1.2,5.2" "male=0 pose=deer-alarm" "male=0 pose=deer-scratch" "male=1 rut=1 winter=.4 pose=stag-stand" "male=1 rut=1 winter=.4 pose=stag-roar gape=1" "male=1 rut=.8 winter=.4 go=3.4,5.1"; kind=red-deer; cam="off=.5,-4.4,.35 shift=-.08,0,.05 aim=a,root fov=36"; m=130;;
wolf) set -- "pose=wolf-look" "pose=wolf-sniff" "pose=wolf-stalk" "go=1.2,5.2" "go=2.6,5.15" "pose=wolf-howl gape=1" "pose=wolf-back" "pose=wolf-bow gape=.5"; kind="wolf male=1 winter=1"; cam="off=.5,-2.9,.3 shift=.02,0,-.08 aim=a,root fov=36"; m=38;;
horse) set -- "pose=horse-stand" "go=0,6 graze=1" "go=1.6,5.3" "pose=horse-alert" "pose=horse-paw" "pose=horse-arch" "go=3.8,5.2" "pose=horse-back"; kind=horse; cam="off=.8,-6.6,.4 shift=.1,0,-.1 aim=a,root fov=36"; m=520;; esac
i=0; for p in "$@"; do i=$((i+1)); printf 'camera %s size=800,520\nview sun 306 20\nview spp 16\nview cloud .15\nview shaded 1\nanimal a kind=%s %s seed=%s budget=.7 mass=%s\n' "$cam" "$kind" "$p" "$((i+2))" "$m" > $out/$k/$i.cast; ./shot.sh $out/$k/$i.cast $out/$k p$i fine=1.3 | grep exposure; done
python3 -c "
from PIL import Image
W=Image.new('RGB',(3200,1040))
for i in range(8): W.paste(Image.open(f'$out/$k/p{i+1}.png'),(800*(i%4),520*(i//4)))
W.save('$out/poses-$k.png')"
