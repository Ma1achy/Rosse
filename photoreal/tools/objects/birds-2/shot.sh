#!/bin/sh
# shot.sh KIND NAME [options of birds-2, and -- options of the developing step]: one portrait, traced and developed into out/
k=$1; n=$2; shift 2; A=""; D=""; t=0; for x in "$@"; do if [ "$x" = "--" ]; then t=1; elif [ $t = 0 ]; then A="$A $x"; else D="$D $x"; fi; done
d=$(dirname "$0"); mkdir -p "$d/out"; "$d/target/release/birds-2" portrait "$k" "$d/out/$n.raw" $A && python3 "$d/../cinematic-light/develop.py" "$d/out/$n.raw" "$d/out/$n.png" $D
