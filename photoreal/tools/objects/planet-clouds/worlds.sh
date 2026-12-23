#!/bin/sh
# worlds.sh SCALE SPP [name ...]: the other worlds and the night side. Weather for Venus and Titan is not simulated: `mars` only fills the slot
q=$1; s=$2; shift 2; want="$*"; mkdir -p $W/pg $W/final; [ $B -nt $W/pg/stamp ] && rm -f $W/pg/page_*; touch $W/pg/stamp
o(){ n=$1; w=$2; m=$3; px=$4; ev=$5; shift 5; case " $want " in "  "|*" $n "*) ;; *) return;; esac; mkdir -p $W/pg/$n; [ $W/pg/stamp -nt $W/pg/$n/stamp ] && rm -f $W/pg/$n/page_*; touch $W/pg/$n/stamp; DEV="$DEV" M=$W/$m AIR=$W/air_$w.bin ./draw.sh $n $(python3 -c "print($px/$q)") $ev --cache $W/pg/$n --scale $q --spp $s "$@" > $W/$n.log 2>&1; cp $W/$n.png $W/final/; echo $n $(grep -E "steps|drawn|rror" $W/$n.log | tr '\n' ' '); }
F="--land $W/flat.f32"
o mars mars mars .0194 2.3 --fov 31 --world mars --kind 1 --top 60 --land $W/mars2k.f32 --alt 13200 --pages 5900:4000 --lon 250 --lat 4 --el 42 --az 265
o venus venus mars .0194 -1.6 --fov 31 --world mars --kind 2 --top 85 $F --alt 23600 --pages 10500:4000 --lon 30 --lat -4 --el 52 --az 90
DEV='--detail 2' o venus-violet venus mars .0194 -1.5 --fov 31 --world mars --kind 2 --top 85 $F --alt 23600 --pages 10500:4000 --lon 30 --lat -4 --el 52 --az 90 --bands violet
o titan titan mars .0194 7.3 --fov 31 --world mars --kind 3 --top 40 $F --alt 10300 --pages 4500:2400 --lon 30 --lat -20 --el -38 --az 80
o titan-limb titan mars .03 6.9 --fov 48 --world mars --kind 3 --top 40 $F --alt 1500 --pitch -35 --head 200 --pages 3500:2000:1000 --lon 30 --lat -20 --el 25 --az 95 --h 1000
DEV='--detail 11' o titan-ir titan-ir mars .0194 6.4 --fov 31 --world mars --kind 3 --top 40 $F --alt 10300 --pages 4500:4000 --lon 40 --lat -32 --el 52 --az 70
o hot-giant hot hot .0194 -6.6 --fov 31 --world hot --kind 4 --top 2000 $F --alt 308000 --pages 137000:4000 --lon -100 --lat 14 --el -4 --az 88
o hot-giant-heat hot hot .0194 0 --fov 31 --bands heat --world hot --kind 4 --top 2000 $F --alt 308000 --pages 137000:4000 --lon -100 --lat 14 --el -4 --az 88
