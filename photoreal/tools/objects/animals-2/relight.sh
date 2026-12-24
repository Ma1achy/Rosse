#!/bin/sh
# relight.sh SCENE DIR NAME [key=v,v ...]: draws again with animals already grown; film.KEY goes to the developing
here=$(dirname "$0"); sc=$1; d=$2; n=$3; shift 3; film=""; cp $d/view.txt $d/$n.view; for a in "$@"; do k=${a%%=*}; v=$(echo "${a#*=}" | tr ',' ' '); case $k in film.*) film="$film ${k#film.}=${a#*=}";; *) grep -v "^$k " $d/$n.view > $d/$n.tmp; echo "$k $v" >> $d/$n.tmp; mv $d/$n.tmp $d/$n.view;; esac; done
$here/../living-ground/draw/target/release/living-draw $sc $(cat $d/with.txt) $d/$n.view $d/$n.raw | tail -1 && python3 $here/../cinematic-light/develop.py $d/$n.raw $d/$n.png $film
