#!/bin/sh
# shot.sh CAST OUTDIR NAME [key=value ...]: grow, trace, develop. film.KEY=VALUE goes to the developing
here=$(dirname "$0"); cast=$1; out=$2; name=$3; shift 3; film=""; rest=""; for a in "$@"; do case $a in film.*) film="$film ${a#film.}";; *) rest="$rest $a";; esac; done
$here/target/release/animals-2 $cast $out $rest || exit 1
[ -n "$SCENE" ] || SCENE=$out/stage.scene
$here/../living-ground/draw/target/release/living-draw $SCENE $(cat $out/with.txt) $out/view.txt $out/$name.raw && python3 $here/../cinematic-light/develop.py $out/$name.raw $out/$name.png $film
