#!/bin/sh
# maps.sh NAME [options]: quick side views of all six in tract colours or paint
d=$(dirname "$0"); n=$1; shift; W=640 H=520 SPP=4 "$d/sheet.sh" $n coarse=2 "$@" >/dev/null 2>&1
