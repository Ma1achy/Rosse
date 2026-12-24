#!/bin/sh
# clip.sh NAME SCENE FRAMES T0 STEP "render keys" "develop keys" : frames by time alone (any of them can be drawn first), then a film of 24 a second
set -eu; cd "$(dirname "$0")"; d="out/clip-${1:?}"; mkdir -p "$d"; i=0; while [ "$i" -lt "$3" ]; do f=$(printf %04d "$i"); if [ ! -f "$d/$f.png" ]; then t=$(python3 -c "print($4+$i*$5)"); ./target/release/craft "$2" "$d/frame.f32" t="$t" $6 2>/dev/null; python3 ../space-builders/develop.py "$d/frame.f32" "$d/$f.png" $7 >/dev/null; python3 label.py "$d/$f.png" "$d/$f.png"; fi; i=$((i+1)); done
ffmpeg -loglevel error -y -framerate 24 -i "$d/%04d.png" -c:v libx264 -crf 19 -pix_fmt yuv420p -movflags +faststart "out/$1.mp4"; ls -la "out/$1.mp4"
