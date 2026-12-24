#!/bin/sh
# nears.sh [NAME ...]: portraits from 3 m of near.txt with their words, into finished/near-NAME.png. env ARGS: more keys for shot.sh
cd "$(dirname "$0")"; mkdir -p finished
while IFS='|' read -r n g aim opt text; do case " ${*:-$n} " in *" $n "*) ;; *) continue;; esac
  env $opt ./near.sh "$n" $aim g="$g" $ARGS > "out/near-$n.log" 2>&1 < /dev/null; t=$(echo "$n" | sed 's/./\U&/'); python3 label.py "out/near-$n.png" "finished/near-$n.png" "$t from three metres" "$text" && echo "$n $(date +%T)"; done < near.txt
