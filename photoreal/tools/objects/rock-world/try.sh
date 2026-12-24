#!/bin/sh
# One picture: try.sh NAME PLACE key=value... ; DEV="stops=.. white=.." for the film step
n=$1; p=$2; shift 2; ./draw/target/release/rock-draw $p out/$n "$@" 2>&1 | grep -v "^$" ; for v in eye heat sound; do if [ -e out/$n.$v.f32 ] && [ out/$n.$v.f32 -nt out/nums.txt ]; then python3 film/develop.py out/$n.$v out/$n-$v.png $DEV; fi; done
