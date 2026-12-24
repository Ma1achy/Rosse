#!/bin/sh
# dev.sh VIEW NAME [key=value ...] : draws a view and develops it through the shared film step. Keys that start with f: go to the film.
here=$(dirname "$0"); mkdir -p "$here/out"; v=$1; n=$2; shift 2; a=""; f=""; for k in "$@"; do case $k in f:*) f="$f ${k#f:}";; *) a="$a $k";; esac; done
"${BIN:-$here/target/release/small-green}" shot $v "$here/out/$n" $a && python3 "$here/../cinematic-light/develop.py" "$here/out/$n.npy" "$here/out/$n.png" white=space $f
