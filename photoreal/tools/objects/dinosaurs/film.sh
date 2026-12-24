#!/bin/sh
# film.sh CAST NAME SECONDS,FPS [key=value ...]: every frame grown, traced and developed with one exposure, joined to out/NAME.mp4. film.gain= sets the exposure.
here=$(cd "$(dirname "$0")"; pwd); cast=$1; n=$2; len=$3; out=$here/out/$n; shift 3; film=""; rest=""; for a in "$@"; do case $a in film.*) film="$film ${a#film.}";; *) rest="$rest $a";; esac; done
mkdir -p "$out"; fps=${len#*,}; fps=${fps%%,*}
"$here/target/release/dinosaurs" "$cast" "$out" film="$len" $rest > "$out/log.txt" || exit 1
for d in "$out"/[0-9][0-9][0-9][0-9]; do "$here/../living-ground/draw/target/release/living-draw" "$(cat "$d/scene.txt")" $(cat "$d/with.txt") "$d/view.txt" "$d/f.raw" > /dev/null && python3 "$here/../cinematic-light/develop.py" "$d/f.raw" "$d.png" grain=0 $film > /dev/null; done
ffmpeg -y -loglevel error -framerate "$fps" -pattern_type glob -i "$out/[0-9][0-9][0-9][0-9].png" -c:v libx264 -crf 18 -pix_fmt yuv420p "$here/out/$n.mp4"
