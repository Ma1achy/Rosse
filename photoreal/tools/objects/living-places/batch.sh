#!/bin/bash
# Many places, two at a time: batch.sh OUT "a b c" [key=value ...]. KEEP names a folder for grown trees.
o=$1; v=$2; shift 2; mkdir -p "$o"; export H=$(cd "$(dirname "$0")" && pwd) O=$o A="$*"; echo "$v" | tr " " "\n" | grep . | xargs -P "${JOBS:-2}" -I{} bash -c 'node --max-semi-space-size=192 --max-old-space-size=7000 "$H/run.ts" "$O" {} threads=2 $A > "$O/{}.log" 2>&1'
