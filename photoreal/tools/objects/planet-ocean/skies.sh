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
# cloud over the views from orbit: once with cloud, once without; cloud.py lays them over the sea
o(){ n=$1; shift; case " $want " in "  "|*" $n "*) for c in 1 0; do $B draw "$@" --clouds $c --w 1600 --h 900 --spp 3 --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin --cache ${PG:-$W/pg} --name over_$n$c 2>&1 | grep drawn; mv $W/c192/over_$n$c.lin $W/dome/; done;; esac; }
o orbit --lon -40 --lat 20 --alt 400 --fov 21 --pitch -46 --head 0 --el 36 --az 8 --pages 700:1600:300,170:2600:390 --sun 170:700:40:14:390
o trains --lon -40 --lat 20 --alt 250 --fov 21 --pitch -46 --head 0 --el 36 --az 8 --pages 700:1600:300,110:2600:240 --sun 110:700:40:14:240
o bloom --lon -20 --lat 48 --alt 700 --fov 34 --pitch -60 --head 0 --el 48 --az 192 --pages 1300:2200:300,420:2800:400 --sun 420:800:40:14:400
