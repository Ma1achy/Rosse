#!/bin/bash
# shoot.sh OUT WORLD VIEW [W H SPP] [build options ...]: builds a view, lays in its animals, draws and develops it. REUSE=1 keeps a built scene; THREADS sets the drawing threads; STOPS the exposure. Working files stay in OUT and are written over.
H=$(cd "$(dirname "$0")" && pwd); O=$1 W=$2 V=$3 N=$2-$3 S=${4:-1600} T=${5:-1000} P=${6:-16}; shift 3; [ $# -ge 3 ] && shift 3
set -e; [ -n "$REUSE" ] && [ -f "$O/$N.scene" ] || node "$H/build.ts" "$O" "$W" "$V" "$@"
printf 'size %s %s\nspp %s\nbounces 4\nthreads %s\n' "$S" "$T" "$P" "${THREADS:-4}" >> "$O/$N.view"
"$H/target/release/cousins" cast "$O/$N.ground" "$O/$N.view" "$O/$N.txt" "$O/$N.ani" size="$S" e=0.6 t="${TIME:-0}"
"$H/../living-ground/draw/target/release/living-draw" "$O/$N.scene" "$O/$N.view" "$O/$N.raw" "$O/$N.ani" | tail -1
E=$(sed -n "s/^expose //p" "$O/$N.view" | tail -1); python3 "$H/../living-ground/develop.py" "$O/$N.raw" "$O/$N.png" "${STOPS:-${E:-0}}" "${ADAPT:-0}" .22 0 1
