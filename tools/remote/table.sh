set -e
mkdir -p out
cat /proc/cpuinfo | grep -m1 "model name"; free -g | head -2
(cd src/alien/old/sky-islands/core && cargo build --release --example table 2>&1 | tail -3)
for v in wide bridge ledge close below evening life; do /usr/bin/time -f "NATIVE $v peak %M KB" src/alien/old/sky-islands/core/target/release/examples/table $v 2>&1 | tee -a out/native.txt; done
ALIEN_LONG=1 npx vitest run --maxWorkers=1 tests/unit/alien-places.test.ts -t "Sundered" 2>&1 | tail -80
