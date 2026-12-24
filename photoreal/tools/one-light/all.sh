#!/bin/sh
# Everything, one scene after another, truth first; each scene's rivals to its own file. all.sh [scenes] ; BIN, HOW as in bench.sh
for s in $(echo ${1:-wood,cave,town,harbour,rings,deep,dusk,lightning,nebula,galaxy,three,echo} | tr , ' '); do
  ./bench.sh truth $s; ./bench.sh score $s
done
