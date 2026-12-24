#!/bin/sh
# worlds.sh SIZE SPP DIR : every world's portrait, each under Here's light
cd "$(dirname "$0")/.."; S=$1 P=$2 D=$3; mkdir -p "$D"; for q in "crisp 55 40" "regret 50 20" "crumb 60 0" "here 48 -30" "nearly 62 -30" "second 58 -120" "further 50 -20" "elbow 60 20" "also 58 30" "goodness 45 -30" "bath 50 10" "slip 55 0" "ouch 62 0" "lump 58 30" "pip 58 0" "enough 52 10"; do set -- $q; ./draw/target/release/little-draw orb "$D/$1.f32" id=$1 phase=$2 lon=$3 lat=${LAT:-10} w=$S h=$S spp=$P bounces=0 stars=0 ${X:-} 2>/dev/null </dev/null; done
