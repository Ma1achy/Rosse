#!/bin/sh
# shot.sh NAME SCENE "render keys" "develop keys": one picture into out/
cd "$(dirname "$0")"; mkdir -p out; ./target/release/craft "$2" "out/$1.f32" $3 2>&1 | grep -v grow; python3 ../space-builders/develop.py "out/$1.f32" "out/$1.png" $4 | cut -c1-150; [ -n "$KEEP" ] || rm -f "out/$1.f32"
