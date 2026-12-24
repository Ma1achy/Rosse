#!/bin/sh
# story.sh SITE DAY FROM TO STEP   the sky hour by hour, in names
for h in $(seq $3 $5 $4); do echo "$h: $(${BIN:-target/release/whole-weather} say site="$1" day=$2 hour=$h | grep '^\[' | tr -d '"[]')"; done
