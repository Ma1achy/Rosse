#!/bin/sh
# clips.sh OUT SKIES view...: three seconds of each view at 24 frames a second, 960 px wide, default setting. B: the program
o=$1; s=$2; shift 2; mkdir -p $o/f
for n in "$@"; do ${B:-target/release/planet-ocean} $n --k 0.6 --tier 1 --frames ${N:-72} --skies $s --out $o/f > /dev/null 2>&1
python3 develop.py --clip $o/f/$n $o/f/$n && ffmpeg -loglevel error -y -framerate 24 -i $o/f/$n-%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $o/$n.mp4 && rm -f $o/f/$n-*; done
