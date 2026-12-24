#!/bin/sh
# clips4.sh grow | pour | down     frames, then an MP4 in $W/final
# grow: ten minutes of a cumulus in ten seconds; that cloud is placed by hand (--hero). pour: a deep layer of sea fog comes over a ridge, twenty-four minutes in ten seconds. down: orbit to the ground through cloud, one field
mkdir -p $W/clip $W/final; k=$1
if [ $k = down ]; then # every frame from the same pages and the same grown clouds, from 25,000 km to 60 m above the sea: nothing is swapped, so nothing can pop
$B draw --frames ${N:-144} --name down --lon -68.02 --lat 7.45 --alt .06 --fov 62 --pitch 12 --head 285 --el 42 --az 250 --grow 13:520:4.5 --pages 11000:3600,2400:2400,520:2000,115:2000:10,30:1200 --q .6 --w 1280 --h 800 --scale .75 --spp 2 --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin 2> $W/down.log
for f in $W/c192/down*.lin; do python3 develop.py $f $W/clip/$(basename $f .lin).png --px .06 --ev .15; done; ffmpeg -y -loglevel error -framerate ${FPS:-12} -i $W/clip/down%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $W/final/down.mp4; exit; fi
N=${N:-120}; i=${FROM:-0}; while [ $i -lt $N ]; do n=$(printf $k%03d $i); if [ ! -s $W/clip/$n.png ]; then case $k in
grow) h=$(python3 -c "print(48.0+$i/$N/6)"); l=$(python3 -c "print(.03+.55*$i/$N)"); px=.038; ev=.3; a="--lon -68.3 --lat 7.3 --alt .5 --fov 32 --pitch 7 --head 340 --el 38 --az 190 --hero 9:1.25:3.2:$l --grow 9:560:5:9 --pages 260:500:90,42:600:22 --sun 10:400:44:6:9,220:240:24:18:80 --hours $h --q .4 --w 1280 --h 720 --scale .65 --spp 1";;
pour) r=$(python3 -c "print(.05+.40*$i/$N)"); px=.06; ev=.3; a="--relief $W/R2.f32:80.1:35.85:0:1 --fog sea=.86,u=8,v=-8,run=$r,eat=25,cold=5,cell=3,clock=$r --lon 80.50 --lat 36.03 --above .6 --fov 50 --pitch -13 --head 297 --el 24 --az 250 --pages 700:400:200 --sun 60:200:30:14 --cache $W/pg --q .5 --w 1280 --h 800 --scale .65 --spp 1";;
esac
THREADS=${THREADS:-4} $B draw $a --grain $((i + 1)) --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin --name $n > $W/clip/$n.log 2>&1 && python3 develop.py $W/c192/$n.lin $W/clip/$n.png --px $px --ev $ev; rm -f $W/c192/$n.lin; fi; i=$((i + 1)); done
ffmpeg -y -loglevel error -framerate $(python3 -c "print($N/10)") -i $W/clip/$k%03d.png -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v libx264 -crf 17 -pix_fmt yuv420p $W/final/$k.mp4
