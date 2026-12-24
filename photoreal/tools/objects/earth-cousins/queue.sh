#!/bin/bash
# queue.sh OUT W H SPP world-view ...: draws views two at a time, two threads each (JOBS, THREADS change that).
export H=$(cd "$(dirname "$0")" && pwd) O=$1 W=$2 T=$3 P=$4 THREADS=${THREADS:-2}; shift 4; mkdir -p "$O"; one() { "$H/shoot.sh" "$O" "${1%-*}" "${1#*-}" "$W" "$T" "$P" > "$O/$1.log" 2>&1 || echo "$1 failed"; grep -h 'drew' "$O/$1.log" | sed "s/^/$1: /"; }; export -f one
printf '%s\n' "$@" | xargs -P "${JOBS:-2}" -I{} bash -c 'one {}'
