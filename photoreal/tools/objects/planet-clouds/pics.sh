#!/bin/sh
# pics.sh OUT.png WIDTH name:options... : several drawings at once side by side work for tuning. Q: scale of the pictures, SPP
o=$1; shift; for a in "$@"; do n=${a%%=*}; r=${a#*=}; (mkdir -p $W/pg; [ $B -nt $W/pg/stamp ] && rm -f $W/pg/page_*; touch $W/pg/stamp; set -- $r; ./draw.sh $n "$@" --scale ${Q:-.5} --spp ${SPP:-1} --cache $W/pg > $W/$n.log 2>&1; echo $n $(grep -E "steps|drawn" $W/$n.log | tr '\n' ' ')); done
