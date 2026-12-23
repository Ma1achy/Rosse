#!/bin/zsh
# The closure lane's runner with this lane's output folder. run.sh <script.js> '<json>' ...
export CC_OUT="$LAB/tmp/bakeoff/inside-shells"
cd "${0:A:h}/../.." && exec nice zsh tools/closure-cache/run.sh "$@"
