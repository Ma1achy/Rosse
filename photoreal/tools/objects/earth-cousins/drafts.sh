#!/bin/bash
# drafts.sh OUT VIEW "world world" [W H SPP] [build options]: small pictures of several worlds, three at a time, one thread each, each stopped after two and a half minutes.
H=$(cd "$(dirname "$0")" && pwd); O=$1 V=$2 L=$3; shift 3; mkdir -p "$O"; printf '%s\n' $L | xargs -P ${JOBS:-3} -I{} sh -c 'w=$1; shift; THREADS=1 timeout 150 "$@" > "'"$O"'/$w-'"$V"'.log" 2>&1 || echo "$w stopped"' _ {} "$H/shoot.sh" "$O" {} "$V" "$@"
grep -h 'animals:\|drew\|short' "$O"/*-"$V".log | cut -c1-420
