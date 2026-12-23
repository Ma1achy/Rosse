#!/bin/sh
# sh batch.sh OUTDIR "common keys" NAME[:extra,keys] ...    many pictures in a row, each logged
o=$1; k=$2; shift 2; mkdir -p $o; for j in "$@"; do n=${j%%:*}; e=$(echo "$j" | sed -n 's/^[^:]*://p' | tr ',' ' '); f=$n; case "$e" in *as=*) f=$(echo "$e" | sed 's/.*as=\([^ ]*\).*/\1/');; esac; OUT=$o BIN=${BIN:-out/bin1} sh shot.sh $f $n $k $e 2>&1 | grep -E "$n:|$f|stops|panick|error|pieces in view|sea "; done
