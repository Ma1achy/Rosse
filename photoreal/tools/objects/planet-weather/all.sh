#!/bin/sh
# sh all.sh DIR SCALE SAMPLES NAME...    one after another (a wood needs some 6 GB); skips what is there; the numbers go to DIR/log
d=$1; s=$2; n=$3; shift 3; mkdir -p $d; for k in "$@"; do [ -f $d/$k.png ] && continue; ${BIN:-./target/release/planet-weather} draw $k $d/$k.raw $s $n >> $d/log 2>&1 && python3 develop.py $d/$k.raw $d/$k.png || echo "FAILED $k" >> $d/log; [ "$KEEP" ] || rm -f $d/$k.raw; done
