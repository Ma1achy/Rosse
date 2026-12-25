#!/bin/bash
mkdir -p out; export CARGO_TARGET_DIR="$PWD/../target"; cd src/fauna/minds/core; cargo test --release --test zz -- --nocapture > ../../../../out/zz.txt 2>&1 || { tail -40 ../../../../out/zz.txt; exit 1; }
grep "^leaf" ../../../../out/zz.txt | sort -t, -k1 | awk 'NR<=12'; grep ZZ ../../../../out/zz.txt
