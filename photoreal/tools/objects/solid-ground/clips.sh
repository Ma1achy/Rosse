#!/bin/sh
# ./clips.sh <folder> <width drawn> <width kept> <every nth frame> <names...>: draws clips with one process a core and joins them (needs ffmpeg).
D=$(cd "$(dirname "$0")" && pwd); out=$1; w=$2; keep=$3; every=$4; shift 4; n=$(nproc); mkdir -p "$out"
"$D/build.sh" clips
for name in "$@"; do rm -rf "$out/$name"; p=0; while [ $p -lt $n ]; do echo "$name $p"; p=$((p + 1)); done; done | xargs -P "$n" -L1 sh -c 'node '"$D"'/build/clips.mjs $0 '"$out"'/$0 $1 '"$n $w $every"' > '"$out"'/$0.$1.log 2>&1'
for name in "$@"; do ffmpeg -loglevel error -y -framerate $((24 / every)) -i "$out/$name/${name}_%04d.ppm" -vf "scale=$keep:-2:flags=area" -c:v libx264 -crf 21 -pix_fmt yuv420p -movflags +faststart "$out/$name.mp4"; done
