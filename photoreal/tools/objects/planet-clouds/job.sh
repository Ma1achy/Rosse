#!/bin/sh
# job.sh NAME ARGS...: one drawing in the background, logged
n=$1; shift; nohup ./draw.sh $n "$@" > $W/$n.log 2>&1 &
