#!/bin/sh
# scene.sh KIND NAME [options, -- developing options]
k=$1; n=$2; shift 2; A=""; D=""; t=0; for x in "$@"; do if [ "$x" = "--" ]; then t=1; elif [ $t = 0 ]; then A="$A $x"; else D="$D $x"; fi; done
d=$(dirname "$0"); mkdir -p "$d/out"; "$d/target/release/birds-2" scene "$k" "$d/out/$n.raw" $A && python3 "$d/../cinematic-light/develop.py" "$d/out/$n.raw" "$d/out/$n.png" $D
