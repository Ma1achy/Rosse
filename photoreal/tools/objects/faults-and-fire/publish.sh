#!/bin/bash
# publish.sh FOLDER : copies finished pictures into a checkout of the images branch
cd "$(dirname "$0")/out"; mkdir -p $1/bands; for f in rift-air slip folds cone ash ridge-air ridge-stand ridge-down columns ice scarp slip-stand rope rope-close lake neck io shield-space shield-rim ladder-0 ladder-1 ladder-2 ladder-3 ladder-4 mud maar skylight wrinkle; do [ -f $f.ppm ] && [ "$(head -c 15 $f.ppm | sed -n 2p | cut -d' ' -f1)" = 1600 ] && ffmpeg -loglevel error -y -i $f.ppm $1/$f.png; done
for f in *-near.ppm *-heat.ppm; do [ -f $f ] && [ "$(head -c 15 $f | sed -n 2p | cut -d' ' -f1)" = 1600 ] && ffmpeg -loglevel error -y -i $f $1/bands/${f%.ppm}.png; done; ls $1
