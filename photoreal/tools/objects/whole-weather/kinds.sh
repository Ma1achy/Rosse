#!/bin/sh
# kinds.sh DIR W H SPP [name ...]   draws kinds one after another, each with its note; skips those already there
d=$1; w=$2; h=$3; n=$4; shift 4; mkdir -p $d; [ $# -gt 0 ] || set -- $(sed -n 's/^ *k!("\([a-z-]*\)".*/\1/p' src/kinds_sheet.rs)
for k in "$@"; do [ -s $d/$k.png ] || { ${BIN:-target/release/whole-weather} kind $k $d/$k.lin w=$w h=$h spp=$n $OPT && ./develop.sh $d/$k.lin $d/$k.png; }; done
