#!/bin/sh
# Every final picture: sh finals.sh OUTDIR
O=$1; MO="moons=[(2.35,-.10,5.4,.0262,[.18,.32,.45,.60,.66,.70,.72,.74]),(-.42,.21,9.3,.0223,[.44,.52,.58,.62,.65,.67,.68,.69])]"
python3 r1.py $O/jupiter-full.png "kind='jupiter',px=2000,ss=2,lon=-75,lat=-5,phase=18,$MO"
python3 r1.py $O/jupiter-crescent.png "kind='jupiter',px=2000,ss=2,lon=-20,lat=12,phase=122,tilt=14"
python3 fly.py towers 2000 1125 $O/cloud-towers.png
python3 fly.py canyon 2000 1125 $O/cloud-canyon.png
python3 near.py spot 2000 1200 $O/great-spot.png
python3 near.py southpole 2000 2000 $O/jupiter-south-pole.png 1.3
python3 r2.py $O/saturn-full.png 2000 2
python3 r2.py $O/saturn-crescent.png 2000 2 "phase=122,lon=60,lat=14,tilt=32,ex=1.8"
python3 near.py hexagon 2000 2000 $O/saturn-hexagon.png 1.3
python3 r1.py $O/neptune-full.png "kind='neptune',px=2000,ss=2,lon=-20,lat=-22,phase=18"
python3 r1.py $O/neptune-crescent.png "kind='neptune',px=2000,ss=2,lon=-10,lat=-15,phase=125"
python3 r1.py $O/uranus-full.png "kind='uranus',px=2000,ss=2,lon=0,lat=40,phase=14"
python3 r1.py $O/uranus-crescent.png "kind='uranus',px=2000,ss=2,lon=0,lat=30,phase=125"
for n in hot puffy subneptune helium spinner dwarf; do python3 beyond.py $n $O/$n-full.png 2000 "phase=45,lat=10"; python3 beyond.py $n $O/$n-crescent.png 2000 "phase=128,lat=10"; done
python3 beyond.py losing $O/losing-air.png 2000 "half=2.6,phase=95"
python3 near.py festoon 2000 1200 $O/festoons.png
python3 clips.py turn $O; python3 clips.py spot $O
python3 bands.py greatstorm $O/saturn-storm.png 1800; python3 bands.py bands $O/jupiter-bands.png 1000; python3 bands.py night $O/jupiter-night.png 2000
