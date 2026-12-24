#!/bin/sh
# film.sh FRAMES : the flight to the door, out/film/approach.mp4 . Frames already drawn are kept, so it can be stopped and started.
cd "$(dirname "$0")"; mkdir -p out/film; n=$1; i=0; cp target/release/builders out/film/builders
while [ $i -lt $n ]; do f=$(printf out/film/%04d $i); u=$(awk "BEGIN{print $i/($n-1)}"); if [ ! -f $f.png ]; then RECORDS=$PWD/records out/film/builders station $f.f32 go=$u seed=$i w=1280 h=720 spp=10 calm=2 hold=1.1 sunup=20 sunaz=60 world=4 turn=2.2 cloud=0.5 2>/dev/null && python3 develop.py $f.f32 $f.png ev=1.3 seed=$i >/dev/null; rm -f $f.f32; fi; i=$((i+1)); done
ffmpeg -y -loglevel error -framerate 24 -i out/film/%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p out/film/approach.mp4
