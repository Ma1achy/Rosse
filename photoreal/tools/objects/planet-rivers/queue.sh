#!/bin/sh
# sh queue.sh OUTDIR < list    pictures one after another; each line is "VIEW [name=..] [grow=..] [key=value ...]". Each drawing uses all cores, so never run two queues.
while read -r l; do [ -n "$l" ] && sh "$(dirname "$0")/shot.sh" "$1" $l < /dev/null; done
