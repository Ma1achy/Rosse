#!/bin/bash
# Builds the maker of the alien seas and what it says of its places; then looks for the spots of six seas on their globes. Results in out/.
set -eo pipefail
R="$PWD"; mkdir -p out; export CARGO_TARGET_DIR="$R/../target"
export CARGO_ENCODED_RUSTFLAGS="$(printf '%s\037%s\037%s\037%s' --remap-path-prefix "$HOME=/build" --remap-path-prefix "$R=/src")"
cd src/alien-seas/core
cargo build --release --target wasm32-unknown-unknown 2>&1 | grep -E "^error|Finished|-->" | head -60
( cd planet-ocean && cargo test --release --lib -- a_place_on_another_world kin_lean only_fit_worlds_grow every_sea_has_its_own_kinds pigments_follow_the_star 2>&1 | grep -E "^test |^error|test result|panicked" ) || echo RUST TESTS RED
cd "$R"; W="$CARGO_TARGET_DIR/wasm32-unknown-unknown/release/alien_seas.wasm"
cp "$W" src/alien-seas/alien-seas.wasm; v=$(sha256sum "$W" | cut -c1-12); echo "VERSION $v $(wc -c < "$W") bytes; paths in it: $(strings "$W" | grep -cE '/home/|/Users/|/root/' || true)"
sed -i -E "s/(alien-seas.wasm', import.meta.url\), ')[0-9a-f]{12}/\1$v/" src/alien-seas/seas.ts
node_modules/.bin/esbuild tools/alien-seas/places.ts --bundle --platform=node --format=esm --outfile=tools/alien-seas/.places.mjs --log-level=error
node tools/alien-seas/.places.mjs src/alien-seas/places.json; cp src/alien-seas/places.json src/alien-seas/alien-seas.wasm out/; wc -c out/*
cat > out/elsewhere.mjs <<'J'
import { readFileSync } from 'node:fs';
const m = new WebAssembly.Module(readFileSync('src/alien-seas/alien-seas.wasm')), told = (f, text, ...a) => { const c = new WebAssembly.Instance(m, {}).exports, b = new TextEncoder().encode(text), to = c.room(b.length); new Uint8Array(c.memory.buffer, to, b.length).set(b); const n = c[f](b.length, ...a); return new Uint8Array(c.memory.buffer, c.at(), 4 * n).slice(); };
for (const at of ['shallows', 'shallows@seed=77,star=5200,flux=1100,lean=0.8', 'shallows@seed=77,star=3100,flux=700,gravity=12,locked=1', 'shallows@seed=78,star=5200,flux=1100', 'dark@seed=77,star=5200,flux=1100', 'purple@seed=77,oxygen=0,star=5200,flux=1100']) {
  const t = performance.now(); try { const said = new TextDecoder().decode(told('conditions', at)).replaceAll('\0', '').slice(0, 700), life = told('life', at + '\n', 2); console.log('ELSEWHERE', at, '|', said, '|', (life.length / 1e6).toFixed(1), 'MB', ((performance.now() - t) / 1000).toFixed(1), 's'); } catch (e) { console.log('ELSEWHERE', at, 'FAILED', String(e).slice(0, 300)); }
}
J
node out/elsewhere.mjs || true
ALIEN_SITES=sea-ice,sea-soda,sea-purple,sea-gaze,sea-skin-red,all-sea-calm node_modules/.bin/vitest run --maxWorkers=1 tests/unit/alien-sites.test.ts -t writes 2>&1 | tail -30
echo SPOTS; grep -E '"(sea-(ice|soda|purple|gaze|skin-red)|all-sea-calm)"' src/ground/kept.json | tee out/spots.txt
