#!/bin/sh
# look.sh OUTNAME "ids" [render keys]: small studio pictures of records, joined into a sheet out/OUTNAME.png
cd "$(dirname "$0")"; n=$1; l=$2; shift 2; mkdir -p out/one; for i in $l; do case $i in [0-9]*) a="seed" ; k="n=$i";; *) a=one; k="id=$i";; esac; ./target/release/instruments $a out/one/$i.f32 $k w=480 h=300 spp=8 bounces=2 calm=2 "$@" 2>&1 | grep -iE 'panic|size|own tri' | cut -c1-90; done; python3 sheet.py out/$n.png $l
