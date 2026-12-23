#!/bin/bash
# run.sh WORLD "options" view[,view] ... : makes the globe once, then one process for each group of views, two at a time
cd "$(dirname "$0")"; W=$1; O=$2; shift 2; B=target/release/planet-geology; find out -name "globe-$W-*" -mmin +240 -delete 2>/dev/null; $B draw $W "" $O 2>/dev/null; printf '%s\n' "$@" | THREADS=${T:-2} xargs -P ${J:-2} -I{} $B draw $W {} $O 2>&1 | grep -v -E 'square|globe'
