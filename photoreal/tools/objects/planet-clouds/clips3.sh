#!/bin/sh
# clips3.sh turn|grow     120 frames, 10 seconds: a hurricane over 3.6 hours; cumulus over 36 minutes, the camera drifting with them.
# Half the reference's steps, stored star depth. ffmpeg then doubles the frame rate by following motion (stated in the design document)
# The hours must stay inside the twelve-hour block the fine page was made for (48 to 60 here): outside it the page holds another generation of patterns, and the picture jumps
mkdir -p $W/clip $W/final; k=$1; i=0; while [ $i -lt 120 ]; do n=$(printf $k%03d $i); if [ ! -s $W/clip/$n.png ]; then case $k in
turn) h=$(python3 -c "print(48.0+3.6*$i/120)"); ev=.1; a="--spp 2 --lon 16.9 --lat 10.4 --alt 900 --fov 50 --pitch -71 --el 30 --az 280 --plain 1 --pages 900:1900:220 --sun 900:900:36:18:220 --w 1280 --h 860";;
grow) h=$(python3 -c "print(48.0+0.6*$i/120)"); ev=.2; a="--spp 1 --ride 1 --lon -68.02 --lat 7.45 --alt 1.6 --fov 58 --pitch 2 --head 285 --el 38 --az 190 --pages 260:900:90,42:1500:22 --sun 42:420:56:7:22,220:360:30:18:80 --w 1280 --h 720";; esac
$B draw $a --q .5 --hours $h --grain $((i + 1)) --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin --name $n > $W/clip/$n.log 2>&1 && python3 develop.py $W/c192/$n.lin $W/clip/$n.png --px .042 --ev $ev; rm -f $W/c192/$n.lin; fi; i=$((i + 1)); done
ffmpeg -y -loglevel error -framerate 12 -i $W/clip/$k%03d.png -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v libx264 -crf 17 -pix_fmt yuv420p $W/final/$k.mp4
