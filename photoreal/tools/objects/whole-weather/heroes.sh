#!/bin/sh
# heroes.sh DIR   the large stills, 1920 x 1200: from the ground and from above
D=$1; mkdir -p $D; B=${BIN:-target/release/whole-weather}; Q="w=1920 h=1200 spp=1 rough=${R:-1.4} tol=0.004 vox=1"
one() { n=$1; f=$2; t="$3"; shift 3; [ -s $D/$n.png ] || { $B pic $D/$n.lin $Q fov=$f "$@" && echo "$t|0|$n|0|0|0||$f" > $D/$n.lin.txt && python3 develop.py $D/$n.lin $D/$n.png; }; }
one storm-40km 58 "Thunderstorm 42 km off, from the ground" site=prairie day=508 hour=16.5 sx=-8 sy=41 look=0 tilt=11
one storm-above 58 "The same storm from 11 km up" site=prairie day=508 hour=16.5 sx=-8 sy=41 look=0 tilt=-6 eye=11
one storm-flash 62 "The same storm after dark, lit by its own flash" site=prairie day=508 hour=20.6 sx=-6 sy=30 look=0 tilt=11 flash=1
one deck-above 66 "Over the sheet of the cold current" site="cold current" day=1032 hour=9 eye=2.0 look=20 tilt=-6
one front-above 66 "Snow cloud of a front from 11 km" site=plain day=60 hour=16.6 eye=11 look=215 tilt=-7
one heaps-above 62 "Fair heaps from 3.5 km" site=plain day=97 hour=15 eye=3.5 look=20 tilt=-9
one snow-hill 60 "Snow on the hills after a front" site="lee of the range" day=${SNOWDAY:-20} hour=10 x=-6 y=-6 look=292 tilt=7 eye=0.03
one evening 62 "Heaps at evening" site=plain day=97 hour=18.35 look=275 tilt=9
