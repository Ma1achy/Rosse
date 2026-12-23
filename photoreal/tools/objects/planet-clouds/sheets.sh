#!/bin/sh
# Every picture at full size, one after another. W: work folder with the maps (see README); B: the program.
# sheets.sh [name ...]
r(){ n=$1; px=$2; ev=$3; shift 3; case " $want " in "  "|*" $n "*) ;; *) return;; esac; ./draw.sh $n $px $ev "$@" > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep drawn $W/$n.log); }
o(){ n=$1; w=$2; m=$3; ev=$4; shift 4; case " $want " in "  "|*" $n "*) ;; *) return;; esac; B="$B" M=$W/$m AIR=$W/air_$w.bin ./draw.sh $n .0194 $ev --fov 31 --spp 4 "$@" > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep drawn $W/$n.log); }
want="$*"; G="--lon -118 --lat -24 --alt 25000 --fov 31 --pages 11000:6000 --spp 4"
r globe-full .0194 0 $G --el 62 --az 290
r globe-half .0194 .3 $G --el 6 --az 280
r globe-crescent .0194 .9 $G --el -50 --az 275
r hurricane .039 0 --lon 16.9 --lat 8.6 --alt 900 --fov 62 --pitch -60 --el 33 --az 280 --pages 1500:3600:400 --h 1100 --spp 4
r towers-orbit .025 .4 --lon -69.5 --lat 2.5 --alt 380 --fov 40 --pitch -29 --head 318 --el 9 --az 235 --pages 1900:2400:900,560:3600:480 --h 1000 --spp 4
r plane .036 .1 --lon -71.9 --lat 5.35 --alt 5 --fov 58 --pitch 8 --head 222 --el 32 --az 305 --pages 500:1500:200,110:3200:80 --h 900 --spp 5
r ground-noon .047 .5 --lon -87.85 --lat -7.9 --alt 0.03 --fov 75 --pitch 20 --head 280 --el 48 --az 190 --pages 300:1200:100,45:3000:25 --h 900 --spp 4
r ground-storm .04 .5 --lon -69.75 --lat 8.55 --alt 0.03 --fov 65 --pitch 14 --head 180 --el 40 --az 110 --pages 300:1200:100,60:3000:35 --h 900 --spp 4
r ground-sunset .047 1.7 --lon -87.85 --lat -7.9 --alt 0.03 --fov 75 --pitch 19 --head 282 --el 2.2 --az 264 --pages 300:1200:100,45:3000:25 --h 900 --spp 4 --shafts 1
r ground-overcast .047 .6 --lon -100.75 --lat -13.6 --alt 0.03 --fov 75 --pitch 20 --head 60 --el 50 --az 150 --pages 300:1200:100,45:3000:25 --h 900 --spp 4
r ground-broken .047 .4 --lon -90.55 --lat -7.2 --alt 0.03 --fov 75 --pitch 20 --head 60 --el 45 --az 150 --pages 300:1200:100,45:3000:25 --h 900 --spp 4
N="--lon -72 --lat -3 --alt 410 --fov 58 --pitch -17 --head 350 --h 1000 --spp 4 --flash 16 --reach 1000 --ahead 1100 --pages 2300:4400:1000"
r night-moon .036 0 $N --el 40 --az 60
r night .036 0 $N --el -30 --az 60
case " $want " in "  "|*" night "*) python3 develop.py $W/c192/night.lin $W/final/night.png --px .036 --add $W/c192/night-moon.lin --addgain 2e-6 --ev 16.6; rm -f $W/final/night-moon.png;; esac
o mars mars mars 1.9 --world mars --kind 1 --top 60 --land $W/mars2k.f32 --alt 13200 --pages 5900:4600 --lon 250 --lat 10 --el 50 --az 250
o venus venus mars -1.6 --world mars --kind 2 --top 85 --land $W/flat.f32 --alt 23600 --pages 10500:4600 --lon 30 --lat 0 --el 50 --az 90
o titan titan mars 6.8 --world mars --kind 3 --top 40 --land $W/flat.f32 --alt 10000 --pages 4500:3000 --lon 30 --lat -20 --el 35 --az 90
o hot-giant hot hot -8 --world hot --kind 4 --top 2000 --land $W/flat.f32 --alt 308000 --pages 137000:4600 --lon -70 --lat 10 --el 20 --az 90
