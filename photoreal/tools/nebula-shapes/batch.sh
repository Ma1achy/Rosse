#!/bin/sh
# batch.sh BIN SCENES OUT_DIR "ids" [render args...]: one region after another (each uses every core); skips finished ones.
B=$1 S=$2 O=$3 I=$4; shift 4; mkdir -p "$O"
for i in $I; do [ -s "$O/$i.png" ] || { "$B" "$S" "$i" "$O/$i" "$@" >> "$O/log.txt" && python3 "$(dirname "$0")/show.py" "$S" "$O/$i.f32"; }; done
