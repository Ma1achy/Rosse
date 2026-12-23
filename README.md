# Matched rays: picture sheets

For `photoreal/docs/matched-rays.md` on cloud/matched-rays. Left: the picture through the instrument's blur, 1344 px wide (448 x 252 render pixels, each drawn as 3 x 3). Right: difference from truth, 6 times display levels, grey = none. Every version in a sheet takes the same number of march steps a frame. `sdss-1`, `hst-1`: the instrument at its native pixel.

| file | what to look for |
|---|---|
| `sun-sdss-1-frames-16.jpg` | near the Sun, held: today's long steps wash out the fine dust and brighten the view; C and G bring it back |
| `sun-hst-1-frames-1.jpg` | one frame alone: F and G are equal, both ahead of today |
| `sun-sdss-1-frames-16-star.jpg` | a bright star beside a lane: no version dims it exactly right |
| `disc-sdss-1-frames-16.jpg` | inside the disc, held |
| `disc-hst-1-moving.jpg` | a turning camera with older rays kept, for both versions (the shipped renderer keeps none) |
| `edge-hst-1-frames-16.jpg` | edge-on: G and C equal, both sharper than today |
| `face-hst-1-frames-16.jpg` | face-on: every version misses the same fine dust network |
| `star-sdss-1-frames-16.jpg` | strong zoom near dust: F is smoother than G, which shows grain |
| `lattice-from-tile-phases.jpg` | contrast raised 30 times: step phases solved on a small tile print a lattice ("tile"); the blue-noise mask does not ("mask"). A = today's jitter |
| `renderer-software-webgpu.jpg` | the real renderer under software WebGPU, 256 x 256 px: today and `?matchedRays=8` |
