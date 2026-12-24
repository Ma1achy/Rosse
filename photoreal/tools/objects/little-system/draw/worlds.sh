#!/bin/sh
# worlds.sh SIZE SPP DIR : every world's portrait, each under Here's light
cd "$(dirname "$0")/.."; S=$1 P=$2 D=$3; mkdir -p "$D"; for q in "crisp 34 40" "regret 31 20" "crumb 37 0" "here 29 -30" "nearly 38 -30" "second 35 -120" "further 31 -20" "elbow 37 20" "also 35 30" "goodness 27 -30" "bath 31 10" "slip 34 0" "ouch 38 0" "lump 35 30" "pip 35 0" "enough 32 10"; do set -- $q; ./draw/target/release/little-draw orb "$D/$1.f32" id=$1 phase=$2 lon=$3 lat=${LAT:-10} w=$S h=$S spp=$P bounces=0 stars=0 ${X:-} 2>/dev/null </dev/null; done
