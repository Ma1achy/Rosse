#!/bin/sh
# shot.sh CAST NAME [key=value ...]: grow, trace, develop into out/NAME.png. film.KEY=VALUE goes to the developing; SCENE=FILE for a place written by ../animals-2/place.ts
here=$(cd "$(dirname "$0")"; pwd); cast=$1; n=$2; out=$here/out/$n; shift 2; film=""; rest=""; for a in "$@"; do case $a in film.*) film="$film ${a#film.}";; *) rest="$rest $a";; esac; done
"$here/target/release/dinosaurs" "$cast" "$out" $rest || exit 1
"$here/../living-ground/draw/target/release/living-draw" "${SCENE:-$out/stage.scene}" $(cat "$out/with.txt") "$out/view.txt" "$out/$n.raw" && python3 "$here/../cinematic-light/develop.py" "$out/$n.raw" "$here/out/$n.png" $film
