#!/bin/sh
# Transpile the light meter, detector and display shaders and compile them, with transport-split's march. Needs python3 and clang++.
set -e; cd "$(dirname "$0")"; mkdir -p build; S=../../src/shaders/photometric; T="python3 ../transport-split/wgsl2cpp.py"
$T $S auto-exposure-hist.wgsl build/meter.gen.hpp meter_block,publish_bins,adapt_auto_exposure
$T $S sky-and-lensing.wgsl build/detector.gen.hpp develop_display,detector_image,sampled_image,expose_cells,cell_extent
for f in meter display; do ${CXX:-clang++} -std=c++20 -O2 -fno-math-errno -w -pthread $f.cpp -o build/$f; done
[ -n "$1" ] || sh ../transport-split/build.sh ../.. march
[ -n "$1" ] || CAP=1000000 sh ../transport-split/build.sh ../.. march-uncapped # fine-step references
