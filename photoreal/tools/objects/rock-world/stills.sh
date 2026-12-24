#!/bin/sh
# Pictures at full quality, one after the other: stills.sh PLACE... ; the plain has thinner air
for p in "$@"; do d=basin; [ $p = plain ] && d=plain; ./draw/target/release/rock-draw $p out/f-$p size=${SIZE:-1600x1000} spp=${SPP:-24} fine=${FINE:-0.007} depth=$d view=${VIEW:-eye}; done; echo all done
