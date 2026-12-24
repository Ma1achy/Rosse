#!/bin/sh
# run.sh NAME SCENE "render keys" "develop keys": one picture into out/
set -e; cd "$(dirname "$0")"; ./target/release/builders "$2" "out/$1.f32" $3 2>&1 | grep -v grow || true; python3 develop.py "out/$1.f32" "out/$1.png" $4
