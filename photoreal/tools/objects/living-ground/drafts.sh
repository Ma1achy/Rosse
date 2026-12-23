#!/bin/bash
# Drafts in parallel: drafts.sh OUT "a b c" [key=value...]
o=$1; shift; v=$1; shift; echo "$v" | tr ' ' '\n' | grep . | xargs -P 4 -I{} node "$(dirname "$0")/run.ts" "$o" {} threads=1 "$@"
