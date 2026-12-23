#!/bin/sh
# start.sh [width height]: start serve.mjs in the background and wait until it is ready (up to 55 s).
cd "$(dirname "$0")"; L="${NB_LOG:-$NB_DIR/../serve.log}"; : > "$L"
nohup setsid node serve.mjs "$@" > "$L" 2>&1 & echo $! > "$NB_DIR/../serve.pid"
i=0; while [ $i -lt 55 ]; do grep -q "^ready\|Error" "$L" && break; sleep 1; i=$((i+1)); done; grep -v 404 "$L"
