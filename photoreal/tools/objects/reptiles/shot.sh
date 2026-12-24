#!/bin/sh
# shot.sh NAME SHOT "tracer keys" "film keys": traces to out/NAME.raw and develops it with the shared film step
cd "$(dirname "$0")"; mkdir -p out; ./target/release/reptiles $2 out/$1.raw $3 && python3 ../cinematic-light/develop.py out/$1.raw out/$1.png $4
