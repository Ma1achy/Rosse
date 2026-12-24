#!/bin/sh
# clips.sh   the clips: a day, a front, a storm that comes over, up through a deck, snow on a hill. Skips frames already there
B=${BIN:-target/release/whole-weather}; Q="w=800 h=450 spp=1 rough=1.8 tol=0.005 vox=0.6 fine=0.6"
[ $# -gt 0 ] || set -- day front storm deck snow
for c in "$@"; do case $c in
 day)   $B film out/f-day frames=48 site=plain day=172 hour=4.6:21.2 look=330 tilt=12 fov=66 $Q ;;
 front) $B film out/f-front frames=36 site=plain day=191 hour=5:20 look=250 tilt=12 fov=66 $Q ;;
 storm) $B film out/f-storm frames=32 site=prairie day=508 hour=16.2:18.4 sx=-46:-4 sy=22:7 look=296 tilt=13 fov=74 $Q ;;
 deck)  $B film out/f-deck frames=36 site="cold current" day=1032 hour=9:9.05 eye=0.15:2.2 y=0:9 look=20 tilt=14:-6 fov=66 $Q ;;
 snow)  $B film out/f-snow frames=30 site="lee of the range" day=${SNOW:-304:362} hour=12 x=-8 y=-6 look=300 tilt=7 fov=58 eye=0.03 $Q ;;
esac; done
