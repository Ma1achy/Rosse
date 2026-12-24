# waits for the first pass, then draws again what the judges changed
while ! grep -q "^done" out/more.log 2>/dev/null; do sleep 10; done
sh go.sh "latch-door weft-door toll-door umbrel-door weft-air" size=1600x1000 spp=30
