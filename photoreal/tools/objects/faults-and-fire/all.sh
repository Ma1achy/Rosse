#!/bin/bash
# all.sh : every picture at full size, one after the other; for the background. SS samples a side
cd "$(dirname "$0")"; export SS=${SS:-2}; C=2048 ./full.sh "ridge-air rift-air slip folds cone shield-space"; ./full.sh "ridge-stand ridge-down columns scarp slip-stand rope rope-close lake neck ice io ash shield-rim"
