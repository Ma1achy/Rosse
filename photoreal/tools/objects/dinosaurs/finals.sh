#!/bin/sh
# finals.sh [NAME ...]: the finished views of finals.txt at full size with their words, into finished/. All of them, or those named
cd "$(dirname "$0")"; mkdir -p finished
while IFS='|' read -r n g st title text; do case " ${*:-$n} " in *" $n "*) ;; *) continue;; esac
  ./shot.sh "casts/$n.cast" "$n" g="$g" film.stops="$st" > "out/$n.log" 2>&1 && python3 label.py "out/$n.png" "finished/$n.png" "$title" "$text" && echo "$n $(date +%T)"; done < finals.txt
