#!/bin/sh
# Small look at a scene's truth: try.sh NAME EXPOSURE
target/release/one-light truth scene=$1 w=320 spp=${3:-8} 2>/dev/null && python3 show.py out/$1.png 320 $2 "$(ls -t out/pic-$1-*-320-truth.f32 | head -1):$1"
