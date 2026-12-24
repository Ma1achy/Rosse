#!/bin/sh
# worlds.sh DIR   the same laws under other air: one picture each
D=$1; mkdir -p $D; B=${BIN:-target/release/whole-weather}; Q="w=${W:-960} h=${H:-600} spp=1 rough=${R:-1.6} tol=0.004 vox=0.8 vary=1"
one() { n=$1; e=$2; f=$3; s=$4; t="$5"; shift 5; [ -s $D/$n.png ] || { $B pic $D/$n.lin $Q fov=$f "$@" && echo "$t|$e|$n|0|0|0||$f" > $D/$n.lin.txt && python3 picture.py $D/$n.lin $D/$n.png star=$s; }; }
one mars-dust 0 62 mars "Dust world: a dust storm at midday" world=mars site=desert day=525 hour=15.3 look=200 tilt=9
one mars-ice 0 62 mars "Dust world: thin ice waves in the dust, morning" world=mars site="lee of the range" day=100 hour=8 look=282 tilt=14
one titan 0 62 titan "Titan's record: methane castles, rain that dries" world=titan site=plain day=90 hour=145.4 look=120 tilt=13
one hot 0 66 earth "Hot, 1.6 bar: storm over a warm sea" world=hot site="trade sea" day=148 hour=9.1 sx=-14 sy=26 look=332 tilt=14
one thick 0 62 earth "Four bars: slow air, low deep cloud" world=thick site=plain day=161 hour=13 look=60 tilt=14
one thin 0 62 earth "A third of a bar: high small heaps" world=thin site=prairie day=351 hour=11.8 look=60 tilt=16
