#!/bin/sh
# skies.sh [name ...]: the skies the views use, drawn by planet-clouds (fourth pass) as five square faces each.
# W: work folder with its maps (c192, land4k.f32, air_earth.bin), B: its program. About 3 minutes a sky on 4 threads.
D=$(dirname $0)/sky.sh; P=300:1300:0,42:2400:0; V=42:560:60:7,250:500:36:18; want="$*"
s(){ case " $want " in "  "|*" $1 "*) sh $D "$@";; esac; }
EXTRA="--grow 13:520:4:0"; export EXTRA
s trade 1200 -68.02 7.45 48 290 0.03 $P $V
s low 1200 -68.02 7.45 5 290 0.03 $P $V
EXTRA=; s fair 1200 -21.3 31.9 48 290 0.03 $P $V
s closed 1000 -96 -45 30 290 0.03 $P $V
s storm 800 16.9 10.0 38 290 0.03 $P $V
