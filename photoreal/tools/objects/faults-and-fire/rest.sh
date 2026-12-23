#!/bin/bash
cd "$(dirname "$0")"; while pgrep -f "bin/ff-.* draw ladder" > /dev/null; do sleep 3; done
SS=2 ./full.sh "io lake rope-close mud maar skylight wrinkle"; C=2048 SS=2 ./full.sh "cone ash ridge-air"; SS=2 ./full.sh "scarp columns ridge-stand ridge-down"; for b in 1 2; do SS=1 ./full.sh "ridge-stand lake cone" "--band $b"; done; C=2048 W=960 H=540 ./full.sh "rift-fly" "--frames 96"; C=512 SS=3 ./full.sh "ladder" "--only 0"; echo rest done
