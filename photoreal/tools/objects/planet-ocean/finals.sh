#!/bin/sh
# Every picture at full size, then the clips. sh finals.sh OUT [stills|clips]
set -e; O=${1:-out}; W=${2:-all}
if [ "$W" != clips ]; then node draw.ts ${VIEWS:-orbit,gust-front,cross,surf,sunset,titan,ice,calm-boat,calm-cliff,calm-plane,breeze-boat,breeze-cliff,breeze-plane,gale-boat,gale-cliff,gale-plane,hurricane-boat,hurricane-cliff,hurricane-plane,strip} --linear --out "$O"; fi
if [ "$W" != stills ]; then for v in ${CLIPS:-calm-boat breeze-boat gale-boat hurricane-boat}; do node draw.ts $v --k 0.6 --tier 1 --frames 72 --out "$O/frames"; ffmpeg -loglevel error -y -framerate 24 -i "$O/frames/$v-%04d.png" -c:v libx264 -crf 17 -pix_fmt yuv420p "$O/$v.mp4"; done; fi
