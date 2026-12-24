while ! grep -q "^done: latch-door weft" out/go.log 2>/dev/null; do sleep 10; done
sh go.sh "pend-door thrum-door" size=1600x1000 spp=30
