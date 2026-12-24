#!/bin/sh
# bands.sh "render keys" : named shots in three bands, one row each: visible | near infrared (1.65, .85, .64 um as red, green, blue) | thermal (12, 10.5, 8.5 um; a black body at 300 K prints middle grey)
cd "$(dirname "$0")"; mkdir -p out/bands; for n in ${ONLY:-station pole city inside cold thick}; do l=$(grep "^$n|" shots.txt); s=$(echo "$l" | cut -d'|' -f2); k=$(echo "$l" | cut -d'|' -f3); d=$(echo "$l" | cut -d'|' -f4); for b in vis near thermal; do ./target/release/builders $s out/bands/$n-$b.f32 $k calm=2 hold=1.1 $1 band=$b </dev/null 2>/dev/null; if [ $b = thermal ]; then e="gain=0.18"; else e="$d"; fi; python3 develop.py out/bands/$n-$b.f32 out/bands/$n-$b.png $e soft=.5 >/dev/null; rm -f out/bands/$n-$b.f32; done; done
python3 - <<'P'
from PIL import Image, ImageDraw
import far_view as F
N='station pole city inside cold thick'.split(); W,H=960,540; S=Image.new('RGB',(3*W+20,len(N)*(H+10)+46),(12,12,13)); d=ImageDraw.Draw(S)
for i,t in enumerate(('visible','near infrared: 1.65, 0.85, 0.64 µm as red, green, blue','thermal infrared: 12, 10.5, 8.5 µm; black body at 300 K = middle grey')): d.text((i*(W+10)+8,8),t,fill=(225,225,225),font=F.font(22))
for j,n in enumerate(N):
    for i,b in enumerate(('vis','near','thermal')): S.paste(Image.open(f'out/bands/{n}-{b}.png').resize((W,H),Image.LANCZOS),(i*(W+10),46+j*(H+10)))
S.save('out/bands/sheet.png')
P
