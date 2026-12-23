# Live observer: pictures from the live renderer

All drawn by the engine itself (branch `cloud/live-observer`) in software WebGPU, 1600 × 1000, with 4 of the march's 16 samples, so the smooth light is a little grainier than on a real card. Nothing is a stand-in sky and nothing was retouched. Lengths are in the hole's own masses; its horizon is at 2.

| Picture | What it shows |
|---|---|
| `inside.png` | from the Sun's place in the disc, a hole 30 masses away: the plane of the Milky Way wraps over and under it, the whole sky is seen a second time inside the ring |
| `outside.png` | the galaxy from outside, the hole 90 masses away over a spiral arm: a complete second galaxy inside the ring |
| `ring.png` | the hole almost in front of the galaxy's centre: the ring |
| `speed-050.png`, `speed-090.png`, `speed-099.png` | flying towards the galactic centre at 0.5, 0.9 and 0.99 of the speed of light, all effects on |
| `falling.png` | falling in, at 3 masses, all effects on: light turns blue at the edge of the dark |
| `inside-the-horizon.png` | at 0.8 masses, the sky a thin bright band |
| `looking-out.png` | at 1.2 masses, straight back out: reddened, ultraviolet light in view, so dust is far darker |
| `spin.png` | a hole with spin 0.95, 12 masses away: the dark is flat on one side, and the stars crowd round it |
| `film-pass.mp4`, `film-speed.mp4` | the hole drifting across the galaxy; rest to 0.99 |

`rounds/` holds small pictures from each round. What each round fixed:

1. First light: ragged edge of the dark; hole too close to recognise the galaxy; all the galaxy's own light missing when the observer was on from the first frame.
2. Edge cut at full resolution; plain frames until the spectra are tabled; better framing.
3. A fixed amount of red from the preset's Hα layer at every shift, which was a tint: now at rest only.
4. A lens so heavy that dust lies in front of it: two segments of the ray. Then the full-size set.
5. Spin: a false noisy arc beside the dark, then missing stars inside the ring. The size of each ray's bundle and the star images now come from the traced light.
