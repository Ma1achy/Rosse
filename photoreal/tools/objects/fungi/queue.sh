#!/bin/sh
# queue.sh FILE : draws the lines of FILE one after another; each line is what dev.sh takes. Lines may be added while it runs.
i=1; while l=$(sed -n "${i}p" "$1"); [ -n "$l" ]; do ./dev.sh $l; i=$((i + 1)); done
