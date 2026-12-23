#!/bin/sh
# sh film.sh OUTDIR VIEW NAME [grow=PLANTS] frames=72 [fps=24] [key=value ...]    a clip: only the water is remade for each frame
o=$1; v=$2; n=$3; shift 3; g=; h=${HERE:-$(cd "$(dirname "$0")" && pwd)}; case "$1" in grow=*) g=${1#grow=}; shift;; esac; mkdir -p "$o/$n"; b="${BIN:-$h/target/release/planet-rivers}"
if [ -n "$g" ]; then [ -f "$o/$n.scene" ] || { "$b" "$v" x "$@" dump="$o/$n.site" && node "$h/bank.ts" "$g" "$o/$n.site" "$o/$n.scene" "$@"; rm -f "$o/$n.site"; }; set -- "$@" plants="$o/$n.scene"; fi
"$b" "$v" "$o/$n/f.raw" "$@"; ls "$o/$n"/f-*.raw | xargs -P 4 -I{} sh -c 'python3 "${STILL:-$0/still.py}" "$1" && python3 "$0/../ground-close/develop.py" "$1" "${1%.raw}.png" ${STOPS:-0}' "$h" {}
ffmpeg -loglevel error -y -framerate ${FPS:-24} -i "$o/$n/f-%04d.png" -vf 'crop=trunc(iw/2)*2:trunc(ih/2)*2' -c:v libx264 -pix_fmt yuv420p -crf 17 "$o/$n.mp4" && rm -f "$o/$n"/*.raw
