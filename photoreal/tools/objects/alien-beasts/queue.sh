#!/bin/bash
# queue.sh OUT JOBS "key=value ..." view view ... : draws views, JOBS at a time
out=$1; n=$2; opt=$3; shift 3; mkdir -p $out; printf '%s\n' "$@" | xargs -P $n -I{} sh -c "timeout 1500 node run.ts $out {} $opt > $out/{}.log 2>&1; tail -1 $out/{}.log"
