#!/bin/sh
# finals.sh DIR "names" [more render keys]: full-size pictures, labelled, into DIR
cd "$(dirname "$0")"; for n in $2; do SECONDS_0=$(date +%s); ./round.sh "$n" "w=1920 h=1080 spp=${SPP:-20} $3" > out/$n.log 2>&1; python3 label.py out/$n.png "$1/$n.png" "$(grep "^$n|" words.txt | cut -d'|' -f2)"; echo "$n $(( $(date +%s) - SECONDS_0 )) s"; done
