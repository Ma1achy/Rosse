#!/bin/sh
# clips.sh DIR : the two films
cd "$(dirname "$0")"; D="${1:?}"
./clip.sh liftoff launch 240 1.6 0.0416667 "id=three-to-the-moon wait=3 az=25 dist=5.9 lz=1.18 sunaz=-130 sunup=4 res=90 bounces=1 w=848 h=480 spp=3 calm=2 hold=0.8" ev=1.0 && cp out/liftoff.mp4 "$D/launch.mp4"
./clip.sh docking dock 216 8 0.25 "sunaz=205 sunup=24 w=960 h=540 spp=5 bounces=3 calm=2 hold=0.8" ev=.6 && cp out/docking.mp4 "$D/docking.mp4"; echo all done
