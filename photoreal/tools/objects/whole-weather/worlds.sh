#!/bin/sh
# worlds.sh DIR   the same laws under other air: one picture each
D=$1; mkdir -p $D; B=${BIN:-target/release/whole-weather}; Q="w=${W:-960} h=${H:-600} spp=1 rough=${R:-1.6} tol=0.004 vox=0.8 vary=1"
one() { n=$1; e=$2; f=$3; s=$4; t="$5"; shift 5; [ -s $D/$n.png ] || { $B pic $D/$n.lin $Q fov=$f "$@" && echo "$t|$e|$n|0|0|0||$f" > $D/$n.lin.txt && python3 develop.py $D/$n.lin $D/$n.png star=$s; }; }
one mars-dust 0 62 mars "Dust world: a storm on its way" world=mars site=desert day=520 hour=12 look=200 tilt=9
one mars-ice 0 62 mars "Dust world: ice cloud behind a ridge" world=mars site="lee of the range" day=100 hour=8 look=282 tilt=14
one titan 0 62 titan "Methane rain at 94 K" world=titan site=plain day=0 hour=297 look=120 tilt=11
one hot 0 62 earth "Hot and thick: five times our water" world=hot site="trade sea" day=100 hour=10 look=200 tilt=12
one thick 0 62 earth "Four bars: slow air, low deep cloud" world=thick site=plain day=161 hour=13 look=60 tilt=12
one thin 0 62 earth "A third of a bar: high small heaps, dark sky" world=thin site=prairie day=140 hour=18 look=60 tilt=12
