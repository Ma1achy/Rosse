#!/bin/sh
# go.sh NAME VIEW [key=value ...]: draws a view to out/NAME.raw, develops it, keeps the log
cd "$(dirname "$0")"; n=$1; v=$2; shift 2; ./target/release/sky-islands view $v out/$n.raw "$@" > out/$n.log 2>&1; ./dev.sh $n >> out/$n.log 2>&1
