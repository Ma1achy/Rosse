# CPU pictures of H II regions

Draws single regions with the shaders' own text (`hii-build.wgsl`, `hii-march.wgsl`, `vt-sample.wgsl`, `dust-field.wgsl`),
transpiled to C++, on clusters taken from the project's own procedural galaxies.

    npx vite-node tools/nebula-shapes/export.ts SCENES 72   # regions, tables, gas maps, line colours
    python3 tools/nebula-shapes/pack.py SCENES
    tools/nebula-shapes/build.sh BIN [other checkout's photoreal dir]
    tools/nebula-shapes/batch.sh BIN SCENES OUT "0 1 2" 1000 4   # size, samples per pixel

Not the shader's: the octree (one span per ray), the light froxel (a constant), the disc's starlight (even, 50 Lsun/pc^2),
the exposure (a percentile). `rt.hpp` and `wgsl2cpp.py` come from tools/transport-split. Needs clang++ and python3 with numpy and Pillow.
