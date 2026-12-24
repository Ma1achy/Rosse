#!/bin/sh
# sheet_a.sh [spp]: the three strips of all kinds at one scale each. Metres; places by hand.
cd "$(dirname "$0")"; P=${1:-6}
A="ids=person,hexagon,first-wheel,blown-lobes,pair-on-a-line,long-way,tower,short-drum,cloud-raft,globe-with-farms,folding-baton,depot"
./target/release/builders row out/ka.f32 $A w=2400 h=1000 spp=$P calm=2 wide=3600 cy=20 x0=-1740 y0=-560 x1=-1720 y1=-430 x2=-1690 y2=-300 x3=-1660 y3=-60 x4=-1450 y4=-480 x5=-1480 y5=-200 x6=-1230 y6=-680 x7=-800 y7=-230 x8=80 y8=-60 x9=1120 y9=-100 x10=-1150 y10=560 s10=0 t10=0 x11=-150 y11=560
./target/release/builders row out/kb.f32 ids=tower,mountain,wheel-valley,bag-roost,hollow-stone,second-sun,held-by-light,pair-valleys,thrower w=2400 h=1000 spp=$P calm=2 wide=39000 cy=0 x0=-19000 y0=-7600 x1=-15000 y1=-7600 x2=-17200 y2=5600 x3=-13700 y3=5400 x4=-9000 y4=4600 x5=-3500 y5=5600 s5=.8 x6=3600 y6=5000 x7=1500 y7=-3200 s7=1.35 t7=.1 x8=-7500 y8=-2300
for k in ka kb; do python3 develop.py out/$k.f32 out/$k.png ev=1.4; done
