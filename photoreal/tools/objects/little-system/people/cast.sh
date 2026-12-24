#!/bin/sh
# cast.sh : figures in the poses that the drawings need, into out/cast/. Joints in degrees, by the shared body builder.
cd "$(dirname "$0")/.."; mkdir -p out/cast; one() { ./shared/body/target/release/body people/tupple.body out=out/cast/$1.bdy seed=$2 cond=$3 pose="$4" > /dev/null & }
one wave 3 0 "upper.l 5 82; lower.l 28; hand.l -20; upper.r -8 -30; lower.r 34; head 6 0 14; thigh.l 6; thigh.r -6"
one stand 5 .3 "upper.l -8 -34; lower.l 28; upper.r -4 -32; lower.r 38; head 8 3 -10"
one up 7 -.2 "upper.l 100 -30; lower.l 95; hand.l 20; upper.r -10 -32; lower.r 24; head -30 0 6; neck -14; thigh.l 5; thigh.r -5"
wait
one hold 9 0 "upper.l 62 -38; lower.l 52; upper.r 62 -38; lower.r 52; head 2 0 16; thigh.l 4 4; thigh.r -4 4"
one both 11 .2 "upper.l 10 78; lower.l 38; upper.r 10 72; lower.r 54; head -14; neck -8; thigh.l 10 6; thigh.r -10 6"
one sit 13 .1 "thigh.l 88 8; shin.l -78; thigh.r 80 10; shin.r -84; upper.l 30 -30; lower.l 40; upper.r 20 -28; lower.r 60; head -12 0 -14"
wait
