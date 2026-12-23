#!/bin/sh
# Every picture at full size, one after another. W: work folder with the maps (see README); B: the program.
# sheets.sh [name ...]
# A name draws that picture only. Pages are kept in $W/pg while the program stays the same.
Q=${Q:-1}; mkdir -p $W/pg $W/final; [ $B -nt $W/pg/stamp ] && rm -f $W/pg/page_*; touch $W/pg/stamp
r(){ n=$1; px=$2; ev=$3; shift 3; case " $want " in "  "|*" $n "*) ;; *) return;; esac; ./draw.sh $n $(python3 -c "print($px/$Q)") $ev "$@" --scale $Q --cache $W/pg $X > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep -E "steps|drawn" $W/$n.log | tr '\n' ' '); }
want="$*"; G="--lon -118 --lat -24 --alt 25000 --fov 31 --pages 11000:6000 --spp 4"
r low-orbit .031 .5 --lon -69.5 --lat 4 --alt 380 --fov 45 --pitch -31 --head 318 --el 8 --az 240 --pages 1900:2400:900,540:3600:440 --h 1000 --spp 4
r cells-orbit .034 .5 --lon -96 --lat -45 --alt 400 --fov 55 --pitch -36 --head 40 --el 20 --az 300 --pages 1900:2400:800,480:3600:380 --h 1000 --spp 4
r globe-full .0194 0 $G --el 62 --az 290
r globe-half .0194 .3 $G --el 6 --az 280
r hurricane .039 .1 --lon 16.9 --lat 8.6 --alt 900 --fov 62 --pitch -60 --el 28 --az 280 --pages 1500:4000:400 --h 1100 --spp 4
r plane .036 .1 --lon -68 --lat 7.5 --alt 9 --fov 60 --pitch -6 --head 285 --el 30 --az 200 --pages 500:1700:200,110:3600:80 --h 900 --spp 4
r ground-noon .047 .4 --lon -21.3 --lat 31.9 --alt 0.03 --fov 75 --pitch 19 --head 20 --el 48 --az 290 --pages 300:1300:100,42:2800:24 --h 900 --spp 4
r ground-sunset .047 1.5 --lon -70.5 --lat 6.0 --alt 0.03 --fov 75 --pitch 18 --head 290 --el 3 --az 268 --pages 300:1300:100,42:2800:24 --h 900 --spp 4
r globe-crescent .0194 .9 $G --el -50 --az 275
N="--lon -72 --lat -1 --alt 410 --fov 58 --pitch -21 --head 350 --h 1000 --spp 4 --reach 1000 --ahead 1000 --pages 2300:4200:1000"
r night-moon .036 0 $N --el 35 --az 60
r night .036 0 $N --el -30 --az 60 --flash 34 --glow 6e-5
case " $want " in "  "|*" night "*) python3 develop.py $W/c192/night.lin $W/final/night.png --px .036 --add $W/c192/night-moon.lin --addgain 8e-7 --ev 18.4; rm -f $W/final/night-moon.png;; esac
