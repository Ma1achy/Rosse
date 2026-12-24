#!/bin/sh
# Rough forms by seed. ./rough.sh OUT "kinds" "seeds" [key=value ...]; four at a time, one thread each.
out=$1; kinds=$2; seeds=$3; shift 3; cd "$(dirname "$0")"
for k in $kinds; do for n in $seeds; do echo "$k $n"; done; done | xargs -P 4 -L 1 sh -c 'k=$1; n=$2; o=$0; node run.ts "$o" one kind=$k n=$n as=$k-$n threads=1 '"$*"' 2>&1 | grep -E "Error|drew" | cut -c1-160' "$out"
