while ! grep -q "^done: pend-door thrum" out/go.log 2>/dev/null; do sleep 10; done
sh go.sh "umbrel-air pend-town weft-air latch-nest" size=1600x1000 spp=30
run() { node run.ts out "$@" 2>&1 | grep -v "^ *at " | tail -2 | cut -c1-200 >> out/go.log; }
X="size=1600x1000"; run toll-town band=sound as=sound-toll-town hi=0.6 spp=20 "words=TOLL, the town in one knock, coloured by when it returns" $X; run umbrel-air as=umbrel-young year=700 spp=20 $X & run umbrel-air as=umbrel-ruin left=900 spp=20 $X & wait; echo "done: all" >> out/go.log
