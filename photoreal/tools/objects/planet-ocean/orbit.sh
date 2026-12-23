#!/bin/sh
# orbit.sh SEAS SKIES view...: lays the planet-clouds cloud over views from orbit (SEAS/view.lin), then develops them
f=$1; d=$2; shift 2; for n in "$@"; do python3 cloud.py $f/$n.lin $d/over_${n}1.lin $d/over_${n}0.lin $f/$n-cloud.lin && cp $f/$n-cloud.lin $f/$n.tmp && mv $f/$n.lin $f/$n-bare.lin && mv $f/$n.tmp $f/$n.lin && sh develop.sh $f $f $n; done
