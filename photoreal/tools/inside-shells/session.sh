#!/bin/zsh
# A debugging session in one lock hold (at most 14 minutes): runs each *.sh put in $CC_JOBS, and lets go after 80 idle seconds.
idle=0
while [ $idle -lt ${CC_IDLE:-40} ]; do
  f=$(ls "$CC_JOBS" | grep '\.sh$' | head -1)
  if [ -n "$f" ]; then idle=0; zsh "$CC_JOBS/$f" > "$CC_JOBS/${f%.sh}.log" 2>&1; mv "$CC_JOBS/$f" "$CC_JOBS/${f%.sh}.done"; else idle=$((idle+1)); sleep 2; fi
done
