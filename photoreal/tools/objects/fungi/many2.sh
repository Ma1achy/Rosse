#!/bin/sh
# many2.sh OUT COLUMNS WIDTH "key=value ..." kind ... : a sheet of kinds in their places
o=$1; c=$2; w=$3; k=$4; shift 4; P=""; for x in "$@"; do ./dev.sh near n-$x kind=$x $k; P="$P out/n-$x.png:$x"; done; python3 sheet.py $o $c $w $P
