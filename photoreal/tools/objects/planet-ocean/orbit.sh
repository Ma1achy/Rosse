#!/bin/sh
# orbit.sh SEAS SKIES view...: lays the planet-clouds cloud over SEAS/view.lin and develops it to SEAS/view-cloud.png. The sea file is left as it is.
f=$1; d=$2; shift 2; for n in "$@"; do python3 cloud.py $f/$n.lin $d/over_${n}1.lin $d/over_${n}0.lin $f/$n-cloud.lin && sh develop.sh $f $f $n-cloud; done
