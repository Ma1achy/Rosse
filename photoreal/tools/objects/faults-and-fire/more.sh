#!/bin/bash
# more.sh : the smaller scenes at full size
cd "$(dirname "$0")"; SS=2 ./full.sh "mud maar skylight wrinkle"; C=2048 SS=3 ./full.sh "cone ash ridge-air"; SS=2 ./full.sh "scarp columns ridge-stand ridge-down"; echo more done
