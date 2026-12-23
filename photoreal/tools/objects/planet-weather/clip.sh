#!/bin/sh
# sh clip.sh NAME DIR FRAMES SCALE SAMPLES RATE   frames, then an mp4 beside them
n=$1; d=$2; ${BIN:-./target/release/planet-weather} film $n $d $3 $4 $5 > $d.log 2>&1; for f in $d/*.raw; do [ -f "$f" ] || continue; python3 develop.py $f ${f%.raw}.png && rm -f $f; done; ffmpeg -loglevel error -y -framerate $6 -i $d/%04d.png -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 17 -pix_fmt yuv420p $d.mp4
