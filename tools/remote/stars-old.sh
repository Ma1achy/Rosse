#!/bin/bash
# Feeding pairs, stars of gas and the pulsar by eye beside the study's own programs; the core of the hole's disc built and held to the study's rows.
set -uo pipefail
root=$PWD; mkdir -p out/pairs out/gas out/stars; pip install -q numpy scipy numba pillow || exit 1
git fetch -q --depth 1 origin cloud/compact-look-4 && git worktree add -q ../old4 FETCH_HEAD || exit 1
git fetch -q --depth 1 origin cloud/stars-look-3 && git worktree add -q ../old3 FETCH_HEAD || exit 1
objects=photoreal/tools/objects; command -v clang++ >/dev/null || { sudo apt-get -q update && sudo apt-get -q install -y clang; }
echo "=== core of the disc"
(cd src/photometric/body/hole/core && RUSTFLAGS="--remap-path-prefix $HOME=/build --remap-path-prefix $PWD=hole" cargo build -q --release --lib --target wasm32-unknown-unknown && cp target/wasm32-unknown-unknown/release/hole_disc.wasm ../hole-disc.wasm && cargo test -q --release 2>&1 | tail -15)
cp src/photometric/body/hole/hole-disc.wasm out/; sha256sum out/hole-disc.wasm; npx vitest run tests/unit/hole-discs.test.ts tests/unit/body-hole.test.ts tests/unit/thick-disc.test.ts 2>&1 | grep -E "✓|×|❯|Assert|Tests|row " | head -60
echo "=== neutron star by eye"
(cd ../old4/$objects/compact-look && W=480 SPP=2 python3 $root/tools/remote/dump_stars.py $root/out/stars/old pulsar-eye pulsar-crescent 2>&1 | grep -v -i warn | tail -3)
python3 tools/stars/compact/draw.py out/stars/new 480 pulsar-eye pulsar-crescent --old out/stars/old 2>&1 | tail -4
echo "=== stars of gas"
(cd ../old3/$objects/stars-look && python3 $root/tools/remote/dump_gas.py $root/out/gas/old .3 2>&1 | grep -v -i warn | tail -12)
python3 tools/stars/compact/draw-gas.py out/gas/new o-star be-star wolf-rayet carbon-star brown-dwarf white-dwarf-rubble wolf-rayet-nebula --old out/gas/old 2>&1 | tail -60
echo "=== feeding pairs"
(cd ../old4/$objects/compact-look && W=480 SPP=2 python3 $root/tools/remote/dump_pair.py $root/out/pairs/old 2>&1 | grep -v -i warn | tail -20)
python3 tools/stars/compact/draw-pair.py out/pairs/new 480 dwarf-nova dwarf-nova-disc dwarf-nova-star dwarf-nova-star-near dwarf-nova-quiet polar --old out/pairs/old 2>&1 | tail -30
for k in gas pairs; do python3 tools/remote/sheet.py out/$k.png out/$k/old out/$k/new $(cd out/$k/old && ls *.npy | sed 's/.npy//') || true; done
rm -rf out/gas out/pairs out/stars; ls -la out
