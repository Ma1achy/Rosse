#!/bin/sh
# sh shot.sh NAME PLACE [key=value ...]    one picture: linear light, grain out, then the film step of ../ground-close. STOPS=0.3 brightens; OUT=folder.
n=$1; p=$2; shift 2; o=${OUT:-out/pics}; mkdir -p $o; B=${BIN:-target/release/planet-effects}
$B shot $p $o/$n.raw "$@" && { [ -n "$RAW" ] || python3 ../planet-rivers/still.py $o/$n.raw; } && python3 ../ground-close/develop.py $o/$n.raw $o/$n.png ${STOPS:-0}
