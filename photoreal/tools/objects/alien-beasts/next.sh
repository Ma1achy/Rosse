#!/bin/bash
# next.sh : after finals.sh, the redone places, the sheet of seeds, then the clips and the three full frames
while pgrep -f finals.sh > /dev/null; do sleep 5; done
./queue.sh out/f2 2 "w=1680 spp=20 bounces=4 threads=2" browsers-place giant-place fliers-place leapers-place drink-place
for k in 0 1 2 3; do node pregrow.ts 1 24 115 $k 4 & done; wait
./queue.sh out/f2 1 "w=2400 spp=20 bounces=4 threads=4" sheet
./clips.sh out/clips
./queue.sh out/f3 1 "w=3024 tall=0.625 spp=16 bounces=4 threads=4 err=1.3" grazers-place browsers-place giant-body
