#!/bin/sh
# sh queue.sh OUTDIR < list    pictures one after another; each line is "VIEW [name=..] [grow=..] [key=value ...]", or "film VIEW NAME ...". Each drawing uses all cores, so never run two queues.
# Works from its own copy of the program, so the code can be changed meanwhile.
h=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); mkdir -p "$1"; cp "$h/target/release/planet-rivers" "$h/shot.sh" "$h/film.sh" "$h/still.py" "$t/"; export BIN="$t/planet-rivers" HERE="$h" STILL="$t/still.py"
while read -r l; do case "$l" in "") ;; film*) sh "$t/film.sh" "$1" ${l#film } < /dev/null;; *) sh "$t/shot.sh" "$1" $l < /dev/null;; esac; done; rm -r "$t"
