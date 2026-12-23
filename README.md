# Pictures of cloud/galaxy-real

All of these are renders. None is a photograph. They are drawn by `photoreal/tools/galaxy-real/preview.py`, a CPU march of the engine's own maps and tables on
`cloud/galaxy-real`, and "taken" by `develop.py` (telescope, exposure, noise, filter stretch). They are **not** frames of the WebGPU engine: on this machine's
software WebGPU the live engine, untouched, leaves blocks of the picture without light (see section 6 of `photoreal/docs/objects/galaxy-real.md`).

| File | What |
|---|---|
| `barred-3024`, `edge-3024`, `spiral-3024`, `floc-3024`, `s0-3024`, `ell-3024` | Finals, 3024 x 1890, Hubble at 20 Mpc, 40 minutes each in F814W, F555W, F435W, with F658N in red; 30 to 40 kpc wide. Tilt 20, 89.6, 35, 32, 62, 30 degrees. Survey-style stretch, one asinh per filter |
| `barred-3024-glow`, `edge-3024-glow` | The same light, linear with a film shoulder |
| `barred-linear-1512x945.npz` | The barred galaxy's linear light, nMgy per pixel, I V B with H-alpha in red |
| `barred-uv` | F336W red, GALEX NUV green, FUV blue, at .3 arcsec (sharper than GALEX) |
| `barred-nir` | Ks red, H green, J blue, at .3 arcsec (sharper than 2MASS) |
| `barred-21cm`, `barred-far-infrared-250um` | Hydrogen column and cool dust at .5 arcsec, one colour each; `-beam6` at 6 arcsec, near what arrays see. 0.25 mm scales as dust times the light on it to the power .35: relative only |
| `twelve-seeds` | Twelve seeds, eight unbarred and four barred, random tilts, one stretch rule |
| `asymmetry` | Same seed with asymmetry 0, 1, 2, beside round 0 |
| `orbit-barred.mp4` | Face-on to edge-on, 72 frames, 960 x 600: smaller than asked, to keep the time down |
| `rounds/` | One or more pictures of each round. The stretch changed at rounds 5, 6 and 11 |
