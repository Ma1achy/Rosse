#!/bin/sh
# shots.sh SHOT VIEWS "scene keys" "film keys": one scene, every camera of the file VIEWS, each developed to out/NAME.png
cd "$(dirname "$0")"; mkdir -p out; ./target/release/reptiles $1 out/x.raw also=$2 $3 || exit 1
for n in $(awk '{print $1}' $2); do python3 ../cinematic-light/develop.py out/$n.raw out/$n.png $4 & done; wait
