#!/bin/sh
# sheet.sh DIR W H SPP [name ...]   many kinds, two at a time on two threads each
d=$1; w=$2; h=$3; n=$4; shift 4; [ $# -gt 0 ] || set -- $(sed -n 's/^ *k!("\([a-z-]*\)".*/\1/p' src/kinds_sheet.rs)
mkdir -p $d; export THREADS=2; for k in "$@"; do echo $k; done | xargs -P 2 -I{} ./kinds.sh $d $w $h $n {}
