#!/bin/zsh
# run.sh <script.js> '<json>' ... from photoreal/. One lock hold, at most 15 minutes.
export SR_OUT="${SR_OUT:-$LAB/tmp/bakeoff/sparse-rays}"
export TMPDIR="$LAB/tmp/tmpdir"; mkdir -p "$TMPDIR"
exec nice -n 5 zsh "$LAB/tmp/gpulock.sh" perl -e 'alarm shift; exec @ARGV' 880 node tools/sparse-rays/run.mjs "$@"
