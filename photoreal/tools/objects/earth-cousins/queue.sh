#!/bin/bash
# queue.sh OUT W H SPP world-view ...: draws views one after another with every thread.
H=$(cd "$(dirname "$0")" && pwd); O=$1 W=$2 T=$3 P=$4; shift 4; mkdir -p "$O"; for n in "$@"; do "$H/shoot.sh" "$O" "${n%-*}" "${n#*-}" "$W" "$T" "$P" > "$O/$n.log" 2>&1 || echo "$n failed"; grep -h 'drew' "$O/$n.log" | sed "s/^/$n: /"; done
