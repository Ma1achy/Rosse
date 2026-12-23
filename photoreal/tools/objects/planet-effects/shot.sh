#!/bin/sh
# sh shot.sh NAME PLACE [key=value ...]    one picture: linear light, grain out, then the film step of ../ground-close. FILM="stops=0.3 key=.2" for the camera; OUT=folder.
n=$1; p=$2; shift 2; o=${OUT:-out/pics}; mkdir -p $o; B=${BIN:-target/release/planet-effects}
$B shot $p $o/$n.raw "$@" && { [ -n "$RAW" ] || python3 py/calm.py $o/$n.raw; } && python3 py/film.py $o/$n.raw $o/$n.png $FILM
