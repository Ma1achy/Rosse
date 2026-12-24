#!/bin/bash
# Clips: clip.sh WORKDIR ANIMALS DRAW walk|run|flock|school FROM TO [STEP]. WORKDIR holds the places made by places.ts (clip.*). 24 frames a second.
W=$1 A=$2 D=$3 K=$4; HERE=$(cd $(dirname $0) && pwd); cd $W
for ((f=$5; f<=$6; f+=${7:-1})); do n=$K-$(printf %03d $f); [ -f $n.png ] && continue; t=$(python3 -c "print($f/24)")
  case $K in
    walk) echo "doe 1.15 -1.4 6.2 4 33" > $n.txt; echo "fawn 1.15 -3.0 7.0 6 44" >> $n.txt; cat clip.view > $n.view; $A cast clip.ground clip.view $n.txt $n.ani size=960 fov=26 near=5.6 rise=1.15 aim=0.62 shift=-0.2 t=$t 2>/dev/null; P=clip.scene; X="fov 26;spp 8;bounces 3;lens 0.006;sun 262 33";;
    run) echo "doe 8.6 -7.5 17 3 31" > $n.txt; echo "doe 8.9 -11 19.5 5 36" >> $n.txt; echo "buck 8.7 -13.5 18 4 39" >> $n.txt; cat clip.view > $n.view; $A cast clip.ground clip.view $n.txt $n.ani size=960 fov=22 near=9 pan=1 aim=0.6 shift=-0.9 t=$t 2>/dev/null; P=clip.scene; X="fov 22;spp 8;bounces 3;lens 0.006;sun 262 33";;
    flock) { cat clip.view; echo; echo "size 960 540"; echo "fov 40"; echo "look -138.62 -49.32 1.40"; } > $n.view; $A flock clip.ground $n.view $n.ani n=60 right=2 ahead=45 up=9 r=70 t=$(python3 -c "print($t-1.0)") gap=1.2 seed=4 2>/dev/null; : > $n.ani.aim; P=clip.scene; X="look -138.62 -49.32 1.40;fov 40;spp 8;bounces 3;sun 285 26";;
    school) : > $n.view; $A school $n.ani t=$t y=2.8 z=0.6 n=1300 r=2.4 seed=2 2>/dev/null; echo > $n.ani.aim; P=empty.scene; X="eye 0 0 0;look 0 1 0.30;fov 66;spp 10;bounces 3;sun 100 62;sea 8;hue 0.0030 0.0125 0.0225;kd 0.28 0.055 0.036;loss 0.46 0.17 0.15;cloud 0.1;sunr 0.10;rad 3;soft 0.6;time $t";;
  esac
  { echo; echo "size 960 540"; echo "$X" | tr ';' '\n'; cat $n.ani.aim; } >> $n.view; $D $P $n.view $n.raw $n.ani >/dev/null; python3 $HERE/../living-ground/develop.py $n.raw $n.png $([ $K = school ] && echo 1.7 || echo 0.15) 0 0.22 0 0; rm -f $n.raw $n.ani $n.ani.aim $n.txt $n.view
done
