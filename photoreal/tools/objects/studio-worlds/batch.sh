#!/bin/sh
# Draws places two at a time: ./batch.sh OUT "name name" [words for draw.ts]
out=$1; names=$2; shift 2; mkdir -p "$out"
echo $names | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'n=$1; o=$2; shift 2; timeout 900 node draw.ts "$o" "$n" "$@" > "$o/$n.log" 2>&1 || { echo "$n failed"; grep -vE "^ |^$" "$o/$n.log" | cut -c1-220 | tail -3; }' _ {} "$out" "$@"
