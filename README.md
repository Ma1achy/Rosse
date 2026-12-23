# Pictures of the planet passes

Drawn by the real WGSL shaders in a software WebGPU driver (no graphics card), 23 Dec 2026. Design, numbers and faults: `photoreal/docs/objects/planet-speed.md` on `cloud/planet-speed`. Camera: exposure, glare from true brightness, film curve; no survey stretch.

| Picture | Shows |
|---|---|
| `globe.png`, `globe-half.png` | the Earth-like planet from 25,000 km, high and low star. 1.6 cloud columns a ray in place of 41 steps |
| `hurricane.png`, `towers.png` | 900 km and 380 km up |
| `plane.png`, `ground.png` | 5 km up between towers; standing under broken cumulus (a straight crease in the large cloud is a known fault) |
| `coast.png` | everything together: streamed carved land, snow, sea, cumulus and air, 14 km up |
| `sea-*.png` | fresh breeze and gale from a boat, sunset glitter. The sky in these is the ocean job's own |
| `compare/*-ref-left-ours-right.png` | CPU reference on the left, our shaders on the right |
| `compare/*-difference-x30.png` | the difference raised 30 times, grey is zero |
| `compare/plane-moving-right-settled-left.png` | last of 24 turning frames beside a settled still |
| `compare/*-cheap-setting-right.png` | reference and the cheap setting |
| `compare/moon-*.png` | airless ground, pages streamed on request, quarter size |
| `compare/lava-crust-ref-left-ours-right.png` | 15 m of a lava lake from above |
| `rounds/` | small pictures from the way there, faults included |
| `linear/*.f16.gz` | linear light: two 32-bit sizes, then rows of four half floats (red, green, blue in cd/m2 up to 65504, share of the background that passes) |
