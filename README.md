# Dark lines across the galaxies: before and after

Code: branch `cloud/dark-lines`. Before = `cloud/octree-base`. Every frame is the converged
16-frame march in software WebGPU (linear raster stage, before the telescope and detector).
Pairs show before on top, after below.

Scene `triple`, pose 26, 3024x1890:

- `triple-lines-x300.png`: the thin, tilted dark lines themselves. Native pixels over one galaxy's
  outer arm, large-scale light divided out, what is left raised 300 times. They are about 0.1% deep.
- `triple-native.png`, `triple-native-x30.png`: a 1024 x 480 crop at native pixels, normal and contrast x30.
- `triple-full.png`, `triple-full-x30.png`: the whole frame at a quarter of the size.
- `triple-full-deep.png`: the same on a log scale down to 1e-12 of the peak. Cut edges, corners,
  steps and bitten rims before; none after. The faint curved arcs that stay are the edge of
  the dust halo's ellipsoid.

One galaxy, after the fix; normal, x30 and log scale: `spiral-edge-after.png`, `spiral-face-after.png`.
`sun-after.png`: from inside the Milky Way disc, normal, x30, and local contrast x30.
