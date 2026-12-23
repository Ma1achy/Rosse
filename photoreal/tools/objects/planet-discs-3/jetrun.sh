# The shared jet (../jets-2) for a small star: the flow has no scale of its own while length x density is kept, so one unit is 10 au here
# and its density 1e4 per cm3 instead of 100 au and 1e3. Both sides share the launch history.
cd "$(dirname "$0")"
for s in 0 1; do python3 ../jets-2/run.py YoungStar 4 ${1:-448} cache/jet-$s.npz side=$s length=96 wide=.25 v=2.2 rj=.8 amp=.2 period=9 fast=2.6 turn=.03 amb=.04 cav=1. tmax=${2:-62} > cache/jet-$s.log 2>&1; done
