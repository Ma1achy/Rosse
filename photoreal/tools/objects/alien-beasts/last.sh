#!/bin/bash
# last.sh : after next.sh, the portraits that were empty
while pgrep -f next.sh > /dev/null; do sleep 5; done
./queue.sh out/f2 2 "w=1680 spp=20 bounces=4 threads=2" giant-body giant-face leapers-face fliers-face ringer-face
