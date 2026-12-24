while ! grep -q "^done: all" out/go.log 2>/dev/null; do sleep 10; done
sh go.sh "pend-cars" size=1600x1000 spp=30
