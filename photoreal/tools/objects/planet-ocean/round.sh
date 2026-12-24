#!/bin/sh
# round.sh DIR N "views": one judged round at half size, on one sheet
d=$1; n=$2; mkdir -p $d/r$n; for v in $3; do ./target/release/planet-ocean isle $v --k ${K:-0.5} --ss ${SS:-3} --err 0.8 --out $d/r$n | grep drawn; sh isle.sh $d/r$n $v; done; python3 sheet.py $d/round-$n.png 2 $(for v in $3; do echo $d/r$n/$v.png; done); rm -f $d/r$n/*.npy; echo DONE $n
