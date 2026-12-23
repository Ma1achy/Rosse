#!/bin/sh
# film.sh FOLDER OUT.mp4 : develops every frame with the same camera and joins them
set -e; for i in 0 1 2 3; do python3 filmdev.py $1 $i 4 & done; wait; ffmpeg -y -loglevel error -framerate ${FPS:-24} -i $1/%04d.png -c:v libx264 -crf ${CRF:-17} -pix_fmt yuv420p $2
