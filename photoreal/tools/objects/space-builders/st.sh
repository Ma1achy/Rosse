#!/bin/sh
# st.sh NAME SCENE "render keys" "develop keys": one picture into out/, tolerant of nothing
cd "$(dirname "$0")"; ./target/release/builders "$2" out/$1.f32 $3 || exit 1; python3 develop.py out/$1.f32 out/$1.png $4
