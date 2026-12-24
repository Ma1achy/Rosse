#!/bin/sh
# relatives.sh : for each of four designs the design itself, two relatives from other seeds and one mix with another, none thrown away
cd "$(dirname "$0")"; B=${B:-./target/release/builders}; mkdir -p out/rel; for w in "now cold 118" "water wing 92" "wing now 92" "cold water 80"; do set -- $w; for v in 0 1 2 m; do case $v in 0) k="";; m) k="with=$2 mix=0.5";; *) k="kin=$v";; esac; $B kin out/rel/x.f32 who=$1 $k guest=0 far=$3 w=960 h=540 spp=10 calm=2 hold=1.1 </dev/null 2>/dev/null; python3 develop.py out/rel/x.f32 out/rel/$1-$v.png ev=$([ $1 = cold ] && echo 3.9 || echo 1.7) soft=.5 >/dev/null; done; done
python3 - <<'P'
from PIL import Image, ImageDraw
import far_view as F
W,H=640,360; N='now water wing cold'.split(); S=Image.new('RGB',(4*W+30,4*(H+8)+40),(12,12,13)); d=ImageDraw.Draw(S)
for i,t in enumerate(('the design','relative, seed 1','relative, seed 2','mixed half and half with: cold, wing, now, water')): d.text((i*(W+10)+8,8),t,fill=(225,225,225),font=F.font(18))
for j,n in enumerate(N):
    for i,v in enumerate('012m'): S.paste(Image.open(f'out/rel/{n}-{v}.png').resize((W,H),Image.LANCZOS),(i*(W+10),40+j*(H+8)))
S.save('out/rel/sheet.png')
P
