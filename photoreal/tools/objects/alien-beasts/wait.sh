#!/bin/bash
# wait.sh LOG N : returns when LOG tells of N finished pictures, or nothing draws any more
until [ $(grep -c "made in" $1) -ge $2 ]; do sleep 5; pgrep -f "queue.sh|clip.ts" >/dev/null || break; done; tail -n 3 $1 | cut -c1-90
