#!/bin/bash
# Every picture of the set at full size.   ./finals.sh OUT
cd "$(dirname "$0")"; O=${1:-out/f}; S="size=1600x1000 spp=12"
./valley.sh $O $S clear=8; ./shoot.sh $O "rocks gorge flows bog pavement pasture boulders seep sink springs line pan dome tufa clouds fog" $S clear=12; ./shoot.sh $O "drifts" $S stops=0.7; ./shoot.sh $O "cave" size=1600x1000 spp=48
