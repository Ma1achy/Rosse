# Pictures for `photoreal/docs/psf-sampling.md` (branch `cloud/psf-sampling`)

Sheets: left column the picture, right column its difference from truth (4 x display levels, grey = none). Truth is on top. Every view is 1152 px wide, three times the rendered pixels, not smoothed. Letters: A today, B rays aimed by the spread, C each ray spread by the telescope's blur, F today's rays with a split blur, H each ray with the stars' small spot, then one shared finishing blur. Red, green and blue are Hubble's I, V and B bands (SDSS sheet: i, r, g).

| file | shows |
|---|---|
| `sun-hst-16-frames`, `disc-…`, `edge-…`, `face-…` | held view, four rays a pixel, true light on every ray: placement alone |
| `edge-hst-1-frames` | one frame, as when moving. B is unusable; H equals today |
| `sun-sdss-16-frames`, `edge-hstclose-16-frames` | rays 4 px apart, wider spreads |
| `sun-hst-16-frames-march` | the renderer's own march steps: every version is equally wrong. Step length is the fault, not the blur |
| `edge-hst-16-frames-march` | the same edge-on: small gain |
| `renderer-sun-held` | the real renderer on software WebGPU, off and on (1024 px a view). On is sharper and grainier |
| `curves-*` | error against rays a pixel, by view and spread |

"hstclose" is the view 2.2 times closer. Near the Sun and in the disc a Hubble-width spread is a test case only: through a real telescope the spread there is far under a pixel.
