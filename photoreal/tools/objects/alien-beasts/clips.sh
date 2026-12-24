#!/bin/bash
# clips.sh OUT : walking, feeding, fleeing, flying, drifting; joined with ffmpeg
o=$1; mkdir -p $o; go() { n=$1; shift; node clip.ts $o/$n "$@" > $o/$n.log 2>&1; c=$1; ffmpeg -y -loglevel error -framerate 24 -i $o/$n/$c-%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $o/$n.mp4; echo "$n made in"; }
go flying fliers place frames=96 t=0.2 follow=1 spp=10
go fleeing leapers place frames=96 t=2.6 follow=0.85 spp=10
go walking giant body frames=96 t=3 follow=1 spp=10 err=2
go feeding grazers body frames=120 t=5 spp=10 err=2.4
