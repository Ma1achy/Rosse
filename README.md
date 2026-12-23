# Jets, lobes, tori and winds: pictures

Drawn on the CPU by `photoreal/tools/objects/jets-nuclei/views.py` on the branch `cloud/jets-nuclei`. All views are 1600 px wide with 4 rays a pixel; the clip is 1280 px with 1 ray. Every volume is marched. "By eye" means visible light with daylight as white, at an exposure no eye would need to share. Radio, infrared and X-ray pictures are coloured by real spectra: the caption under each says which band is which colour. Where stars or a galaxy lie behind a radio picture, they are a second, optical exposure.

Order of the light: linear scene, telescope glare, exposure, film curve. Wide-range radio maps also use an asinh stretch, as surveys do.

| File | Shows |
|---|---|
| `base-1.png` … `base-4.png` | The foot of a jet with its black hole, on bent light rays, at 86, 230 and 345 GHz: near, the same from 17 degrees as M87 is seen, middle, far |
| `m87-1.png`, `m87-2.png`, `m87-3.png` | A kiloparsec jet by eye in its giant elliptical: middle, near, far |
| `m87_radio-1.png`, `m87_radio-2.png` | The same jet in radio, and the direction of its magnetic field from polarisation |
| `fourkinds-1.png` | Powerful double with hot spots, threads and old red gas near the galaxy |
| `fourkinds-2.png` | Slow, edge-dimmed plumes |
| `fourkinds-3.png` | Narrow-angle tail |
| `fourkinds-4.png` | Restarted source inside its own dying lobes |
| `rings-1.png` | Repeated outbursts: arcs in the lobes |
| `xray-1.png`, `xray-2.png` | Cluster gas pushed aside by the powerful double, and the same divided by its mean profile |
| `nucleus-1.png` … `nucleus-3.png` | Dusty nucleus by eye from 24, 64 and 88 degrees |
| `nucleus-4.png` … `nucleus-6.png` | The same three angles in the infrared |
| `ioncone-1.png`, `ioncone-2.png` | A galaxy whose own gas is lit by the hidden nucleus: by eye, and in line filters |
| `youngstar-1.png` … `youngstar-3.png` | A young star's jet: whole flow and near view by eye, whole flow at 2.1 micron |
| `clip.mp4` | Six seconds along a kiloparsec jet: camera follows, threads and fronts stream past, 520 years a second |
| `rounds/` | One small sheet per round, r0 to r10, with the faults that were still there |

Lobes, plumes, tails and hot cluster gas cannot be seen by eye at all; that is why they are shown only in radio and X-ray.

## Rounds: worst faults found and fixed

| Round | Worst faults | Fix |
|---|---|---|
| 0–1 | flat cut ends, bites out of the lobes, blown-out heads | solve the foot of the perpendicular by walking the nodes; closed heads; colour from three real bands |
| 2–3 | threads like combed yarn, white lobes, galaxy glare too strong | wide threads added to narrow ones, ageing raised, film curve that keeps hue |
| 4–5 | tail hidden, field pattern at the hole wound up into fur, torus cut by a sphere | new view; pattern turns rigidly; density fades to nothing |
| 6–7 | radio jet clipped flat, bow shocks overexposed, no visible cone | gentler stretch, thinner cooling layers, narrower torus opening |
| 8 | measured: threads 0.12 kpc wide, skewness 6.5, far from maps (about 1 kpc, about 1) | wider threads and a cap on field strength: 0.74 kpc and 1.4 |
| 9–10 | knots like separate jellyfish, colour bands too tidy | weaker, longer fronts; patchy ageing |

Known limits: a small gash in the left plume where it bends tighter than its own width; the by-eye galaxy in `ioncone-1` is foggy because its stars are smooth light; the shock lists are recipes, not flow solutions.
