#!/bin/sh
# dome.sh NAME SIZE lon lat el az alt pages sun [air]: five square faces of the planet-clouds sky, as linear light
n=$1; w=$2; shift 2; d=$W/dome; mkdir -p $d; P="--lon $1 --lat $2 --el $3 --az $4 --alt $5 --pages $6 --allpages 1 --sun $7 --fov 90 --w $w --h $w --spp ${SPP:-2} --out $W/c192 --land $W/land4k.f32 --air ${8:-$W/air_earth.bin} --cache ${PG:-$W/pg} $EXTRA"
i=0; for h in 0 90 180 270; do $B draw $P --pitch 0 --head $h --name dome_$n$i 2>&1 | grep -E "pages|drawn"; mv $W/c192/dome_$n$i.lin $d/$n$i.lin; i=$((i+1)); done
$B draw $P --pitch 90 --head 0 --name dome_${n}4 2>&1 | grep drawn; mv $W/c192/dome_${n}4.lin $d/${n}4.lin
