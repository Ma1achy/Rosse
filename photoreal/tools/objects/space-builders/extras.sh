#!/bin/sh
# extras.sh [spp]: one ship at eight dates from the same place in the same light; one view in three bands
cd "$(dirname "$0")"; P=${1:-12}; mkdir -p out/x; B=./target/release/builders; K="spp=$P calm=2 hold=1.1 top=70"
V="wx=-.5 wy=-.5 wz=-1 far=1.1e7 ex=105 ey=110 ez=170"; i=0; for d in "done=.12" "done=.45" "done=.8" "done=1" "left=40" "left=150" "left=400" "left=1500"; do i=$((i+1)); $B cycler out/x/d$i.f32 $V $d $K w=960 h=540; python3 develop.py out/x/d$i.f32 out/x/d$i.png ev=1.4 >/dev/null; done
W="ex=1420 ey=820 ez=-1330 wx=-.7 wy=-.8 wz=.55 ly=120 turn=2.2"; for b in vis near thermal; do $B wheel out/x/$b.f32 $W $K band=$b w=1280 h=720; done; python3 develop.py out/x/vis.f32 out/x/vis.png ev=1.3 >/dev/null; python3 develop.py out/x/near.f32 out/x/near.png ev=1.3 >/dev/null; python3 develop.py out/x/thermal.f32 out/x/thermal.png gain=0.28 glare=0 >/dev/null
python3 - <<'P'
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(size=s); pale = (232, 230, 222)
def grid(l, c, w, h, title, sub, out):
    n = (len(l) + c - 1) // c; o = Image.new('RGB', (c * w, 110 + n * h), (16, 17, 20)); d = ImageDraw.Draw(o); d.text((30, 16), title, fill=pale, font=F(42)); d.text((30, 70), 'offline drawing. ' + sub, fill=(160, 160, 156), font=F(23))
    for i, (f, t) in enumerate(l): x, y = i % c * w, 110 + i // c * h; o.paste(Image.open(f'out/x/{f}.png').convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 20, y + h - 40), t, fill=pale, font=F(24), stroke_width=3, stroke_fill=(0, 0, 0))
    o.save(out)
grid([('d1', 'the keel and the first plates'), ('d2', 'half way round'), ('d3', 'nearly closed'), ('d4', 'lived in'), ('d5', '40 years empty'), ('d6', '150 years empty'), ('d7', '400 years empty'), ('d8', '1 500 years empty: frame and hull still turn')], 2, 960, 540, 'One ship at eight dates', 'Same place, same light; two numbers in its record change: how far built, how long left', 'out/eight-dates.png')
grid([('vis', 'visible: .61 .55 .465 um as red, green, blue'), ('near', 'near infrared: 1.65 .85 .64 um; green is leaf: the valley shows behind its glass'), ('thermal', 'thermal: 12 10.5 8.5 um, against a black body at 300 K; no lamp, no sun, own warmth only')], 1, 1920, 1080, 'The wheel in three bands', 'Ultraviolet, radio and X-ray are not done', 'out/bands.png')
P
