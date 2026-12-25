#!/bin/bash
# Old makers and new ones side by side: wasm byte for byte, every top-level function of the changed files over many inputs.
set -u; R=$PWD; mkdir -p out; export WORK=$R/../work OLD=$R/../old; mkdir -p "$WORK" "$OLD"
git archive HEAD | tar x -C "$OLD"; (cd "$OLD" && git init -q . && git apply tools/remote/old.patch && echo "old tree made"); ln -s "$R/node_modules" "$OLD/node_modules"
rustc -V | tee out/said.txt
echo "=== unit"; npx vitest run --maxWorkers=2 tests/unit/one-of-each.test.ts 2>&1 | tail -30 | tee -a out/said.txt
echo "=== functions"; for f in $(cat tools/remote/changed.txt); do timeout 400 node tools/remote/same.mjs $f 2>&1 | cut -c1-1500; done | tee out/functions.txt; echo "files differing: $(grep -c DIFFERS out/functions.txt), not run: $(grep -c 'NOT RUN' out/functions.txt)" | tee -a out/said.txt
echo "=== lint"; npx eslint $(cat tools/remote/changed.txt) src/core/stirs.ts src/core/lattice.ts src/core/black-body.ts tests/unit/one-of-each.test.ts 2>&1 | tail -40 | tee -a out/said.txt
# both trees are built at one path, for the names of a build hang on where it stands
P=$R/../at; B() { rm -rf "$P"; mkdir -p "$P"; cp -r "$1/src" "$P/src"; while read d n w x; do cd "$P/src/$d"; fl="--remap-path-prefix=$HOME=/build"$'\x1f'"--remap-path-prefix=$(cd "$P" && pwd)=/src"; [ -n "$x" ] && fl="$fl"$'\x1f'"-C"$'\x1f'"target-feature=+simd128"
  CARGO_TARGET_DIR="$WORK/target-$2" CARGO_ENCODED_RUSTFLAGS="$fl" cargo build --release --lib --target wasm32-unknown-unknown >"$WORK/$2-$n.log" 2>&1 || { echo "FAIL $2 $n"; grep -A8 '^error' "$WORK/$2-$n.log" | head -40; continue; }
  cp "$WORK/target-$2/wasm32-unknown-unknown/release/$n.wasm" "$WORK/$2-$n.wasm"; done < "$R/tools/remote/crates.txt"; cd "$R"; }
B "$OLD" old; B "$R" new
echo "=== wasm" | tee -a out/said.txt; mkdir -p out/wasm; while read d n w x; do a="$WORK/old-$n.wasm"; b="$WORK/new-$n.wasm"; c="$R/src/$w"; if cmp -s "$a" "$b"; then e="new = old"; else e="new differs $(stat -c%s "$a") $(stat -c%s "$b")"; cp "$a" "out/wasm/old-$n.wasm"; cp "$b" "out/wasm/new-$n.wasm"; fi; cmp -s "$a" "$c" && k="old = committed" || k="old is not the committed build"; cmp -s "$b" "$c" && k="$k, new = committed"; echo "$n: $e; $k"; done < tools/remote/crates.txt | tee -a out/said.txt
echo "=== tests of the makers build" | tee -a out/said.txt; for d in core/shared ground/valley land-makers/crags/core sea-maker/core weather/core land-makers/geology/core alien-seas/core ground/niches; do (cd src/$d && CARGO_TARGET_DIR="$WORK/target-t" cargo check --tests >"$WORK/t.log" 2>&1 && echo "$d ok" || { echo "$d FAILS"; grep -A6 '^error' "$WORK/t.log" | head -20; }); done | tee -a out/said.txt
