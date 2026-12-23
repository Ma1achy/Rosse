#!/bin/sh
# sh shot.sh OUTDIR SCALE SAMPLES NAME...    pictures one after another; the drawing itself uses all cores
o=$1; s=$2; n=$3; shift 3; mkdir -p "$o"
for k in "$@"; do ./target/release/ground-close "$k" "$o/$k.raw" "$s" "$n" && python3 develop.py "$o/$k.raw" "$o/$k.png" ${STOPS:-0}; done
