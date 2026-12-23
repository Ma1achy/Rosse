#!/bin/sh
# pics.sh OUT.png WIDTH name:options... : several drawings at once side by side work for tuning. Q: scale of the pictures, SPP
o=$1; shift; for a in "$@"; do n=${a%%=*}; r=${a#*=}; (set -- $r; ./draw.sh $n "$@" --scale ${Q:-.5} --spp ${SPP:-1} > $W/$n.log 2>&1; echo $n $(grep -E "steps|drawn" $W/$n.log | tr '\n' ' ')); done
