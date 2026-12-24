#!/bin/bash
cd "$(dirname "$0")"; while ! grep -q "rest done" out/rest.log; do sleep 5; done; SS=2 ./full.sh "ridge-down columns ridge-stand scarp"; C=512 SS=3 ./full.sh "ladder" "--only 0"; echo last done
