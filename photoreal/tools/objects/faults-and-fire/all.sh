#!/bin/bash
# all.sh : every picture at full size, one after the other; for the background
cd "$(dirname "$0")"; C=2048 SS=3 ./full.sh "folds cone ash rift-air slip ridge-air"; SS=2 ./full.sh "ridge-stand ridge-down columns ice scarp slip-stand rope rope-close lake neck io"; C=2048 SS=2 ./full.sh "shield-space shield-rim ladder"; C=2048 W=1280 H=720 ./full.sh "rift-fly" "--frames 120"
for b in 1 2; do SS=2 ./full.sh "ridge-stand lake cone" "--band $b"; done; echo everything done
