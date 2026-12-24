#!/bin/sh
# look.sh OUT SKIES WIDTH SS shot...: draws and develops shots of the coast; EXTRA goes to the program
o=$1; s=$2; w=$3; q=$4; shift 4; for n in "$@"; do target/release/planet-ocean coast $n --w $w --ss $q --skies $s --out $o $EXTRA 2>&1 | grep -E "packets|panic|^$n|rock|light|map" | tr '\n' ' '; echo; python3 $(dirname $0)/photo.py $o $n $n-old; done
