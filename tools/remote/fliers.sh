#!/bin/bash
# Which way of life and weight put the names of the old sheet of fliers where they stand.
mkdir -p out
for a in "soarer,0,0 soarer,4,0 soarer,8,0 soarer,14,0" "soarer,0,1 soarer,0,2 flier,14,1 flier,14,2" "flier,2.5,1 flier,1.5,2 flier,2.5,2 flier,1,1" "soarer,20,0 soarer,2.5,0 soarer,1,0 soarer,6,0"; do node --max-old-space-size=3000 tools/fauna/run.mjs tools/remote/fliers.ts $a 2>&1 | tee -a out/fliers.txt & done; wait
