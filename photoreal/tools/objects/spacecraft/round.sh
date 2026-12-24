#!/bin/sh
# round.sh LIST "render keys" : draws the named shots of shots.txt (all if LIST is -) into out/NAME.png, JOBS at a time
cd "$(dirname "$0")"; mkdir -p out; grep -v '^#' shots.txt | while IFS='|' read -r n s k d; do case " $1 " in " - "|*" $n "*) printf '%s\0%s\0%s\0%s\0' "$n" "$s" "calm=2 hold=0.8 $k $2" "$d";; esac; done | xargs -0 -n4 -P "${JOBS:-1}" ./shot.sh
