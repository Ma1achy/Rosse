#!/bin/sh
# film.sh SCENE CAST OUT NAME SECONDS FPS [key=value ...]: grows, moves, draws and joins a film. Frames are drawn as they come and thrown away
here=$(dirname "$0"); sc=$1; cast=$2; out=$3; name=$4; sec=$5; fps=$6; shift 6; mkdir -p $out; rm -f $out/0*
$here/target/release/animals-2 $cast $out film=$sec,$fps "$@" > $out/log.txt || exit 1
for v in $out/0*.view; do f=${v%.view}; $here/../living-ground/draw/target/release/living-draw $sc with=$f.ani $v $f.raw > /dev/null; [ -n "$gain" ] || gain=$(python3 $here/../cinematic-light/develop.py $f.raw $f.png | sed 's/.*exposure \([0-9.]*\);.*/\1/'); python3 $here/../cinematic-light/develop.py $f.raw $f.png gain=$gain grain=0 > /dev/null; rm $f.raw $f.ani; done
ffmpeg -y -loglevel error -framerate $fps -pattern_type glob -i "$out/0*.png" -c:v libx264 -crf 17 -pix_fmt yuv420p $out/$name.mp4; tail -1 $out/log.txt
