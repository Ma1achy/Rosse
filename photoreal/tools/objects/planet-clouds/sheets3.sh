#!/bin/sh
# sheets3.sh [name ...]: the pictures of the third pass at full size. W: work folder with the maps (see README); B: the program.
# --sun half:cells:levels:top[:ahead] stores depth toward the star. against-the-sun also needs: python3 export_air.py haze $W/air_haze.bin
# Q scale (1), SPP samples a pixel (4)
Q=${Q:-1}; SPP=${SPP:-4}; mkdir -p $W/pg $W/final; [ $B -nt $W/pg/stamp ] && rm -f $W/pg/page_*; touch $W/pg/stamp; want="$*"
r(){ n=$1; px=$2; ev=$3; shift 3; case " $want " in "  "|*" $n "*) ;; *) return;; esac; ./draw.sh $n $(python3 -c "print($px/$Q)") $ev "$@" --scale $Q --spp $SPP --cache $W/pg > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep -E "steps|drawn" $W/$n.log | tr "\n" " "); }
r hurricane .039 .1 --lon 16.9 --lat 8.6 --alt 900 --fov 62 --pitch -60 --el 28 --az 280 --pages 1330:3300:400 --sun 1330:1300:40:18:400 --h 1100
r hurricane-eye .02 .1 --lon 16.9 --lat 11.6 --alt 400 --fov 34 --pitch -68 --el 28 --az 280 --pages 700:1200:250,190:2600:240 --sun 190:700:40:18:240,700:500:30:18:250 --h 1100
r cells-orbit .034 .5 --lon -96 --lat -45 --alt 400 --fov 55 --pitch -36 --head 40 --el 20 --az 300 --pages 1900:2400:800,480:3600:380 --sun 480:900:40:18:380,1900:600:30:18:800 --h 1000
r cells-close .02 .5 --lon -97.5 --lat -45.6 --alt 400 --fov 32 --pitch -42 --head 40 --el 22 --az 300 --pages 420:2600:400 --sun 420:900:40:18:400 --h 1000
r low-orbit .031 .5 --lon -69.5 --lat 4 --alt 380 --fov 45 --pitch -31 --head 318 --el 8 --az 240 --pages 1900:2400:900,540:3600:440 --sun 540:900:40:18:440,1900:700:30:18:900 --h 1000
r plane .036 .1 --lon -68 --lat 7.5 --alt 9 --fov 60 --pitch -6 --head 285 --el 30 --az 200 --pages 500:1700:200,110:3600:80 --sun 110:760:50:8:80,500:500:36:18:200 --h 900
r storm-day .03 .3 --lon 97.27 --lat 8.72 --alt 0.4 --fov 64 --pitch 16 --head 0 --el 32 --az 235 --q .7 --pages 400:1500:130,52:1900:34 --sun 52:520:56:17:34,380:420:36:18:130 --h 1000
r storm-night .03 13.9 --lon 97.27 --lat 8.72 --alt 0.4 --fov 64 --pitch 16 --head 0 --el -30 --az 60 --flash 3 --reach 14 --ahead 33 --glow 6e-5 --q .7 --pages 400:1500:130,52:1900:34 --h 1000
r glory .03 .2 --lon -96 --lat -45 --alt 4.5 --fov 50 --pitch -38 --head 60 --el 38 --az 240 --pages 200:1300:20,30:2600:7 --sun 30:600:40:4:7,200:500:30:18:20 --h 1000
AIR=$W/air_haze.bin; export AIR; r against-the-sun .047 .3 --lon -21.3 --lat 31.9 --alt 0.03 --fov 70 --pitch 15 --head 8 --el 5.5 --az 7 --shafts 1 --pages 300:1300:100,42:2400:24 --sun 42:640:70:7:24,250:500:36:18:80 --h 900; unset AIR
r rain .018 .9 --lon 97.13 --lat 9.0 --alt 0.15 --fov 30 --pitch 7 --head 87 --el 13 --az 229 --q .7 --pages 300:1100:60,34:2000:14 --sun 34:480:50:17:14,300:400:36:18:60 --h 1000
r ground-noon .047 .4 --lon -21.3 --lat 31.9 --alt 0.03 --fov 75 --pitch 19 --head 20 --el 48 --az 290 --pages 300:1300:100,42:2800:24 --sun 42:560:60:7:24,250:500:36:18:80 --h 900
r globe-full .0194 0 --lon -118 --lat -24 --alt 25000 --fov 31 --el 62 --az 290 --pages 11000:6000
# moonlight for the night storm: the same view by day, 2.5e-6 as bright (full moon, PRIOR)
r storm-night-moon .03 0 --lon 97.27 --lat 8.72 --alt 0.4 --fov 64 --pitch 16 --head 0 --el 40 --az 140 --q .7 --pages 400:1500:130,52:1900:34 --sun 52:520:56:17:34,380:420:36:18:130 --h 1000
[ -s $W/final/storm-night-moon.png ] && python3 develop.py $W/c192/storm-night.lin $W/final/storm-night.png --px $(python3 -c "print(.03/$Q)") --add $W/c192/storm-night-moon.lin --addgain 2.5e-6 --ev 14.6 && rm -f $W/final/storm-night-moon.png
