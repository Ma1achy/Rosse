#!/bin/sh
# sheets.sh [spp]: all kinds at one scale a strip, beside a tower and a mountain, and the mixes. Metres; places by hand.
cd "$(dirname "$0")"; P=${1:-12}; mkdir -p out/sheet; B=./target/release/builders; R="w=2880 spp=$P calm=2 hold=1.1 top=70"
$B row out/sheet/a.f32 $R h=1240 ids=person,hexagon,first-wheel,blown-lobes,pair-on-a-line,long-way,tower,short-drum,cloud-raft,globe-with-farms,folding-baton,depot wide=3600 cy=10 x0=-1740 y0=-640 x1=-1715 y1=-520 x2=-1690 y2=-400 x3=-1670 y3=-210 x4=-1420 y4=-560 x5=-1500 y5=-20 x6=-1190 y6=-700 x7=-760 y7=-210 x8=120 y8=-20 x9=1180 y9=-60 x10=-1130 y10=560 s10=0 t10=0 x11=-420 y11=560
$B row out/sheet/b.f32 $R h=1240 ids=tower,mountain,wheel-valley,bag-roost,hollow-stone,second-sun,held-by-light,thrower,pair-valleys wide=44000 cy=0 x0=-21000 y0=-8600 x1=-16500 y1=-8600 x2=-19400 y2=5600 x3=-15500 y3=5400 x4=-10200 y4=5000 x5=-3600 y5=5600 s5=.5 t5=.5 x6=3200 y6=5000 x7=-6200 y7=-3600 x8=6500 y8=-3800 s8=1.35 t8=.1
$B vast out/sheet/c.f32 $R h=900 wide=7.4e7
$B vast out/sheet/d.f32 $R h=900 star=1
$B row out/sheet/m.f32 $R h=1000 ids=short-drum,drum-with-farms,drum-by-winged-people wide=3100 x0=-1160 x1=-150 x2=1010 cy=10
$B row out/sheet/r.f32 $R h=1000 ids=drum-by-a-red-star wide=1700 star=3300 light=.33
for k in a b m r; do python3 develop.py out/sheet/$k.f32 out/sheet/$k.png ev=1.5 >/dev/null; done; python3 develop.py out/sheet/c.f32 out/sheet/c.png ev=1.4 >/dev/null; python3 develop.py out/sheet/d.f32 out/sheet/d.png ev=2 >/dev/null
python3 - <<'P'
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(size=s); W = 2880; pale = (228, 226, 218); dim = (160, 160, 156)
def strip(k, wide, cy, words, bar, note):
    a = Image.open(f'out/sheet/{k}.png').convert('RGB'); d = ImageDraw.Draw(a); s = a.width / wide
    for x, y, t, *u in words:
        X = a.width / 2 + x * s; Y = a.height / 2 - (y - cy) * s; d.text((X, Y), t, fill=pale, font=F(23), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
        if u: d.text((X, Y + 25), u[0], fill=dim, font=F(18), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    n, t = bar; d.line([(a.width - 60 - n * s, a.height - 50), (a.width - 60, a.height - 50)], fill=pale, width=4); d.text((a.width - 60, a.height - 80), t, fill=pale, font=F(24), anchor='rm'); d.text((40, 24), note, fill=pale, font=F(30)); return a
A = strip('a', 3600, 10, [(-1700, -672, 'a person in a suit'), (-1610, -560, 'hexagon', '46 m'), (-1590, -455, 'first wheel', '78 m'), (-1540, -290, 'blown lobes', '125 m'), (-1420, -700, 'pair on a line', '450 m'), (-1420, 130, 'the long way', '218 m, a ship that never stops'), (-1010, -712, 'tower', '330 m'), (-760, -640, 'short drum', '500 m'), (120, -640, 'cloud raft', '800 m, floats in a hot world'), (1180, -700, 'globe with farms', '1 200 m'), (-1130, 500, 'folding baton', '1 000 m from one launch'), (-420, 460, 'depot', '136 m')], (500, '500 m'), 'Up to a kilometre')
B = strip('b', 44000, 0, [(-20600, -9200, 'the same tower'), (-16500, -9200, 'mountain', '3 200 m'), (-19400, 3500, 'wheel valley', '1 800 m'), (-15400, 3500, 'rubble bag', '1 900 m'), (-10200, 1300, 'hollow stone', '3 400 m, does not turn'), (-3600, 2500, 'second sun', '4 000 m'), (3200, 2500, 'held by light', '5 000 m, 1.5 g a square metre'), (-6200, -5900, 'thrower', '8 200 m of track on a moon'), (11000, -9000, 'paired valleys', '9 000 m, two that turn against each other')], (5000, '5 km'), 'One to twenty kilometres')
C = strip('c', 7.4e7, 0, [(-2.6e7, -8.6e6, 'hung ring', 'runs round a world; lines let down from it'), (-5.5e6, -8.6e6, 'turning lines', 'tips dip into the thin air'), (1.05e7, 8.2e6, 'a moon and its line'), (1.35e7, -8.2e6, 'open ring', '2 000 km, stuff nobody has'), (2.75e7, -8.6e6, 'great ring', '10 000 km, stuff nobody has')], (1.2742e7, 'one Earth across'), 'Beside whole worlds. Lines and the hung ring are drawn some 10 000 times too thick, or they could not be seen')
D = strip('d', 10.6, 0, [(-3.6, -1.35, 'thin swarm', 'each point some thousand plates'), (0, -1.52, 'shells for thinking', 'each lives on the heat of the one inside'), (3.5, -1.35, 'pushed star', 'a mirror over a fifth of its sky')], (1, 'Earth to Sun'), 'Round a star. The stars are drawn nine times too wide')
def pile(l, title, sub, out):
    h = 130 + sum(a.height for a in l) + 8 * len(l); o = Image.new('RGB', (W, h), (16, 17, 20)); d = ImageDraw.Draw(o); d.text((40, 22), title, fill=pale, font=F(48)); d.text((40, 84), sub, fill=dim, font=F(25)); y = 130
    for a in l: o.paste(a, (0, y)); y += a.height + 8
    o.save(out)
pile([A, B, C, D], 'Twenty-five kinds from one maker, each strip to one scale', 'offline drawing. Lists of parts with values: records/kinds.json', 'out/all-kinds.png')
M = strip('m', 3100, 10, [(-1160, -440, 'short drum'), (-150, -440, 'mixed', 'with the globe\'s farms and the depot\'s shade'), (1010, -440, 'the same drum', 'ordered by winged people'),], (500, '500 m'), 'Parts lent and moved by name')
R = strip('r', 1700, 0, [(0, -440, 'the mix by a small red star', 'a third of the light: cells three times as wide, farms under lamps')], (500, '500 m'), ''); R = R.resize((W, 1000)) if R.width != W else R
pile([M, R], 'Mixes', 'offline drawing. One to add, one by another star, one for another body', 'out/mixes.png')
P
