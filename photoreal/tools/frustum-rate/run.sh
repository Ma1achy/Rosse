#!/bin/zsh
# run.sh <script.js> '<json>' ... from photoreal/. One lock hold, at most 15 minutes.
export FR_OUT="$LAB/tmp/bakeoff/frustum-rate"
export TMPDIR="$FR_OUT/tmp"; mkdir -p "$TMPDIR"
exec zsh "$LAB/tmp/gpulock.sh" perl -e 'alarm shift; exec @ARGV' 890 node tools/frustum-rate/run.mjs "$@"
