#!/bin/sh
# Bundles one tool of this folder for Node: ./build.sh paths  ->  build/paths.mjs
cd "$(dirname "$0")" && for f in "$@"; do ../../../node_modules/.bin/esbuild $f.ts --bundle --platform=node --format=esm --outfile=build/$f.mjs --log-level=warning; done
