#!/bin/sh
# clips.sh approach | motion        frames, then an MP4
mkdir -p $W/clip
case $1 in
approach) $B draw --out $W/m --land $W/land4k.f32 --air $W/air_earth.bin --name ap --frames ${N:-96} ${ONLY:+--only $ONLY} --lon -71.9 --lat 5.35 --alt 5 --fov 58 --pitch 8 --head 222 --el 32 --az 305 --w 960 --h 540 --spp ${SPP:-2} --pages 11000:3400,2600:2600,620:2600:60,150:2600:80
  for f in $W/m/ap*.lin; do n=$(basename $f .lin); python3 develop.py $f $W/clip/$n.png --px .05 --ev 0; done
  ffmpeg -y -loglevel error -framerate 24 -i $W/clip/ap%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $W/final/approach.mp4;;
motion) i=0; while [ $i -lt ${N:-48} ]; do h=$(python3 -c "print(36.0 + 12.0 * $i / 47)"); n=$(printf mo%03d $i)
  $B fine --out $W/m --w 1024 --hours $h --about -118:-30:.05 --fine fmo.f32 && $B draw --out $W/m --fine fmo.f32 --hours $h --land $W/land4k.f32 --air $W/air_earth.bin --name $n --lon -118 --lat -30 --alt 9000 --fov 56 --el 55 --az 290 --w 800 --h 800 --spp 1 --pages 9000:2300 && python3 develop.py $W/m/$n.lin $W/clip/$n.png --px .07 --ev 0; i=$((i + 1)); done 2> $W/motion.log
  ffmpeg -y -loglevel error -framerate 12 -i $W/clip/mo%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $W/final/weather-12h.mp4;;
esac
