#!/bin/sh
# Waits until log $1 has $2 lines, or the batch has ended.
while [ $(wc -l < "$1") -lt "$2" ] && pgrep -f batch.sh > /dev/null; do sleep 4; done; tail -3 "$1" | cut -c1-80; pgrep -f batch.sh > /dev/null || echo "batch has ended"
