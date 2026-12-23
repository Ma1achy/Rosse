#!/bin/bash
# Full-size pictures one after another: queue.sh OUT "a b c" [key=value...]
o=$1; shift; v=$1; shift; for n in $v; do node "$(dirname "$0")/run.ts" "$o" $n "$@"; done
