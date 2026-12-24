#!/bin/sh
# clip.sh NAME VIEW KEY FROM TO FRAMES GAIN [key=value ...] : frames of a view while KEY runs from FROM to TO, one exposure for all, joined at 24 a second
n=$1; v=$2; k=$3; a=$4; b=$5; m=$6; gain=$7; shift 7; mkdir -p out/$n; i=0
while [ $i -lt $m ]; do f=$(printf %03d $i); t=$(awk "BEGIN{print $a+($b-$a)*$i/($m-1)}"); [ -f out/$n/$f.png ] || { ./dev.sh $v $n/$f $k=$t "$@" f:gain=$gain f:grain=0.004 > /dev/null; rm -f out/$n/$f.npy; }; i=$((i + 1)); done
ffmpeg -v error -y -framerate 24 -i out/$n/%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" out/$n.mp4
