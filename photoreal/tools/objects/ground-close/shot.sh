#!/bin/sh
# sh shot.sh OUTDIR SCALE SAMPLES NAME...    pictures one after another; the drawing itself uses all cores. stops.txt: camera setting for bright and dark worlds
o=$1; s=$2; n=$3; shift 3; mkdir -p "$o"; bin=${BIN:-./target/release/ground-close}
for k in "$@"; do $bin "$k" "$o/$k.raw" "$s" "$n" && python3 develop.py "$o/$k.raw" "$o/$k.png" $(awk -v k="$k" '$1==k{print $2, $3+0;f=1} END{if(!f)print 0, 0}' stops.txt); done
