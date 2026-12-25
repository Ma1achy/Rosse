#!/usr/bin/env bash
# Draws both ships with the old tracer, builds the core, writes the cameras of their scenes and runs the tests that ask the new core. Never joins.
set -uo pipefail
ROOT=$PWD; mkdir -p out; rustc --version
(cd tools/remote/sheet && cargo build --release 2>&1 | grep -E "^error|Finished" -A9 | cut -c1-300)
export B="$ROOT/tools/remote/sheet/target/release/sheet"
if [ -x "$B" ]; then mkdir -p "$ROOT/drawn"; cd "$ROOT/drawn"; . "$ROOT/tools/remote/sheet/blip.sh"; . "$ROOT/tools/remote/sheet/mary.sh"; cd "$ROOT"; python3 -m pip install -q pillow 2>&1 | tail -1; python3 -c "
from PIL import Image; import glob,os
for f in glob.glob('drawn/*.ppm'): Image.open(f).save('out/'+os.path.basename(f)[:-3]+'png')"; fi
sh tools/made/build.sh 2>&1 | grep -E "^error|bytes" -A9 | cut -c1-300
H=$(sha256sum src/made/made.wasm | cut -c1-12); perl -pi -e "s/'[0-9a-f]{12}'\);\$/'$H');/" src/made/core.ts; grep -n "made.wasm" src/made/core.ts | cut -c1-140; cp src/made/made.wasm out/
MADE_VIEWS="hail-mary|hail-mary-parted|hail-mary-near|two-ships|two-ships-head|among-the-rods|behind-the-rods" npx vitest run --maxWorkers=1 --testTimeout=3000000 tests/unit/made/views.test.ts 2>&1 | grep -E "LOG|Error|passed|failed"; cp src/made/views.json src/made/core.ts out/
npx vitest run --maxWorkers=4 tests/unit/made/opens.test.ts tests/unit/made/order.test.ts tests/unit/made/core.test.ts tests/unit/made/ship.test.ts tests/unit/made/stage.test.ts tests/unit/nods/nods.test.ts tests/unit/interface/listed.test.ts 2>&1 | grep -vE "^ *(✓|stdout)" | tail -70
