#!/bin/sh
# one.sh NAME SCENE "render keys" "develop keys" : one picture into out/NAME.png
cd "$(dirname "$0")"; mkdir -p out; ./target/release/green-engineers "$2" "out/$1.f32" $3 && python3 ../little-system/draw/prints.py "out/$1.f32" "out/$1.png" $4 && rm "out/$1.f32"
