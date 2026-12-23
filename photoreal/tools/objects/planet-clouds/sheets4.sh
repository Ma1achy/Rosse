#!/bin/sh
# sheets4.sh [name ...]: the pictures of the fourth pass. W: work folder with the maps (see README); B: the program. Q scale, SPP samples, X extra options
# Ground patches: node relief.ts LON LAT HALF N $W/NAME.f32 (listed below)
Q=${Q:-1}; SPP=${SPP:-4}; P=$W/pg/$(md5sum $B | cut -c1-8); [ -d $P ] || rm -rf $W/pg/????????; mkdir -p $P $W/final; # pages belong to one build of the program
 want="$*"
r(){ n=$1; px=$2; ev=$3; shift 3; case " $want " in "  "|*" $n "*) ;; *) return;; esac; ./draw.sh $n $(python3 -c "print($px/$Q)") $ev "$@" --scale $Q --spp $SPP --cache $P $X > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep -E "steps|drawn|solved|eye|panic" $W/$n.log | tr "\n" " "); }
patch(){ [ -s $W/$5.f32 ] || node relief.ts $1 $2 $3 $4 $W/$5.f32; }
patch -82 27 45 900 R1; patch 79.6 35.9 45 900 R2; patch -77 25 140 900 R3
V="--relief $W/R1.f32:-82:27:.6:1 --pages 700:1000:200,60:1200:30 --sun 60:400:30:14"
r valley-fog .035 .5 $V --fog night=8,make=6 --lon -82.03 --lat 27.05 --above .55 --fov 58 --pitch -13 --head 325 --el 9 --az 75 --h 1000
r fog-inside .035 .6 $V --lon -82 --lat 27 --fog night=9,make=14 --above .02 --fov 60 --pitch 2 --head 60 --el 14 --az 100 --h 1000
C="--relief $W/R2.f32:79.6:35.9:0:1 --lon 79.7 --lat 36.05 --pages 700:1000:200,60:1200:30 --sun 60:400:30:14"
r sea-fog .035 .7 $C --fog sea=.28,u=6,v=-6,run=3,eat=30,cold=6,cell=4 --alt 1.1 --fov 55 --pitch -8 --head 150 --el 14 --az 245 --h 1000
r storm-day .03 .3 --lon 97.27 --lat 8.72 --alt 0.4 --fov 64 --pitch 16 --head 0 --el 32 --az 235 --tower 26:440:33 --pages 400:1500:130,52:1900:34 --sun 45:450:56:17:34,380:420:36:18:130 --h 1000
r plane .036 .1 --lon -68 --lat 7.5 --alt 9 --fov 60 --pitch -6 --head 285 --el 30 --az 200 --grow 28:700:4.5:30 --pages 500:1700:200,110:3600:80 --sun 34:680:40:8:30,110:560:40:14:80,500:400:36:18:200 --h 900
r trade .036 .2 --lon -68.02 --lat 7.45 --alt 1.2 --fov 58 --pitch 6 --head 285 --el 38 --az 190 --grow 13:520:4:10 --pages 260:900:90,42:1500:22 --sun 16:480:40:6:10,220:360:30:18:80 --h 900
r wave-clouds .035 .2 --relief $W/R3.f32:-77:25:.6:1 --wave 19:-4:.9 --lon -77.4 --lat 25.1 --above .6 --fov 60 --pitch 17 --head 285 --el 12 --az 225 --pages 700:1000:200,60:1500:30 --sun 60:500:40:16:20 --h 1000
r wave-orbit .03 .2 --relief $W/R3.f32:-77:25:.6:1 --wave 19:-4:.9 --lon -77.3 --lat 22.4 --alt 260 --fov 40 --pitch -42 --head 6 --el 35 --az 230 --pages 700:1200:250,75:1800:277 --sun 75:700:40:16:277 --h 1000
r low-orbit .031 .5 --lon -69.5 --lat 4 --alt 380 --fov 45 --pitch -31 --head 318 --el 8 --az 240 --pages 1900:2400:900,540:3600:440 --sun 540:900:40:18:440,1900:700:30:18:900 --h 1000
r cells-orbit .034 .5 --lon -96 --lat -45 --alt 400 --fov 55 --pitch -36 --head 40 --el 20 --az 300 --pages 1900:2400:800,480:3600:380 --sun 480:900:40:18:380,1900:600:30:18:800 --h 1000
r globe-full .0194 0 --lon -118 --lat -24 --alt 25000 --fov 31 --el 62 --az 290 --pages 11000:6000
r ground-noon .047 .4 --lon -21.3 --lat 31.9 --alt 0.03 --fov 75 --pitch 19 --head 20 --el 48 --az 290 --pages 300:1300:100,42:2800:24 --sun 42:560:60:7:24,250:500:36:18:80 --h 900
