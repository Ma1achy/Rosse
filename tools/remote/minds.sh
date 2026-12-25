#!/bin/bash
# Builds the herds and chases, the shared motion and the casts from one state, holds them to the old numbers, and runs the tests of everything that moves. Results in out/.
set -eo pipefail
RED=""
R="$PWD"; mkdir -p out; export CARGO_TARGET_DIR="$R/../target"; W="$CARGO_TARGET_DIR/wasm32-unknown-unknown/release"
export CARGO_ENCODED_RUSTFLAGS="$(printf '%s\037%s\037%s\037%s' --remap-path-prefix "$HOME=/build" --remap-path-prefix "$R=/src")"
put() { cp "$1" "$2"; v=$(sha256sum "$2" | cut -c1-12); sed -i -E "s/($(basename "$2")', import.meta.url\), ')[0-9a-f]{12}/\1$v/" "$3"; cp "$2" out/; echo "VERSION $(basename "$2") $v $(wc -c < "$2") bytes; paths in it: $(strings "$2" | grep -cE '/home/|/Users/|/root/' || true)"; }
wasm() { ( cd "$1" && cargo build --release --lib --target wasm32-unknown-unknown 2>&1 | grep -E "^error|Finished|-->" | head -60 ); }
# Every fault of the compiler at once, before anything long.
for c in minds motion cast; do echo "CHECK $c"; ( cd src/fauna/$c/core && cargo check $([ $c = cast ] && echo "--lib --target wasm32-unknown-unknown" || echo --all-targets) 2>&1 | grep -E "^error|^ +-->|Finished" | head -60 ) || true; done
wasm src/fauna/minds/core; put "$W/rosse_exact_minds.wasm" src/fauna/minds/minds.wasm src/fauna/minds/minds.ts
( cd src/fauna/minds/core && cargo run --release --example print ) > out/minds.txt 2> out/minds-build.txt || { tail -40 out/minds-build.txt; exit 1; }
cat out/minds.txt; python3 -c "import sys,json; print('[\n'+',\n'.join(json.dumps([int(a),int(b),int(c),d]) for a,b,c,d in (l.split() for l in open('out/minds.txt')))+'\n]')" > tests/unit/kinds/minds.old.json; cp tests/unit/kinds/minds.old.json out/
wasm src/fauna/motion/core; put "$W/rosse_motion.wasm" src/fauna/motion/motion.wasm src/fauna/motion/motion.ts
wasm src/fauna/cast/core; put "$W/cast.wasm" src/fauna/cast/cast.wasm src/fauna/cast/cast.ts
for c in minds motion; do echo "RUST TESTS $c"; ( cd src/fauna/$c/core && cargo test --release 2>&1 | grep -E "^test |^error|test result|panicked" ) || { echo "RUST TESTS RED $c"; RED="$RED $c"; }; done
cp src/fauna/minds/core/Cargo.lock out/minds.Cargo.lock || true
npx tsc --noEmit -p . > out/types.txt 2>&1 || { head -30 out/types.txt; RED="$RED types"; }
node_modules/.bin/vitest run --maxWorkers=4 --reporter=default --reporter=json --outputFile.json=out/tests.json tests/unit/kinds/minds.test.ts tests/unit/kinds/cast tests/unit/kinds/bred tests/unit/kinds/first-animals tests/unit/kinds/sea-animals tests/unit/kinds/ages tests/unit/kinds/red-deer tests/unit/wasm-paths tests/unit/motion > out/tests.txt 2>&1 || true
grep -vE "^ *✓" out/tests.txt | tail -200
# The runner's own late messages are not faults: the tests' record says what failed, and that anything ran.
node -e "const r = JSON.parse(require('fs').readFileSync('out/tests.json')); console.log('PAGE TESTS', r.numPassedTests, 'passed', r.numFailedTests, 'failed'); process.exit(r.numTotalTests > 100 && !r.numFailedTests && r.testResults.every(f => f.status === 'passed') ? 0 : 1)" || RED="$RED page"
rm -f out/tests.json; if [ -n "$RED" ]; then echo "RED:$RED"; exit 1; fi; echo "ALL GREEN"
