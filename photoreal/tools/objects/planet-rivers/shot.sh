#!/bin/sh
# sh shot.sh OUTDIR VIEW [name=NAME] [grow=PLANTS] [key=value ...]    one picture: plants if asked for, linear light, then the film step of ../ground-close. STOPS=0.3 brightens.
o=$1; v=$2; shift 2; n=$v; g=; h=${HERE:-$(cd "$(dirname "$0")" && pwd)}; case "$1" in name=*) n=${1#name=}; shift;; esac; case "$1" in grow=*) g=${1#grow=}; shift;; esac; mkdir -p "$o"; b="${BIN:-$h/target/release/planet-rivers}"
if [ -n "$g" ]; then [ -f "$o/$n.scene" ] || { "$b" "$v" x "$@" dump="$o/$n.site" && node "$h/bank.ts" "$g" "$o/$n.site" "$o/$n.scene" "$@"; rm -f "$o/$n.site"; }; set -- "$@" plants="$o/$n.scene"; fi
"$b" "$v" "$o/$n.raw" "$@" && python3 "${STILL:-$h/still.py}" "$o/$n.raw" && python3 "$h/../ground-close/develop.py" "$o/$n.raw" "$o/$n.png" ${STOPS:-0}
