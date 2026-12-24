#!/bin/sh
# many.sh OUT COLUMNS WIDTH "key=value ..." kind ... : a sheet of kinds
o=$1; c=$2; w=$3; k=$4; shift 4; P=""; for x in "$@"; do ./dev.sh study m-$x kind=$x $k >/dev/null; P="$P out/m-$x.png:$x"; done; python3 sheet.py $o $c $w $P
