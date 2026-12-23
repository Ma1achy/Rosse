# Disc elements: picture sheets

Drawn on the CPU by `photoreal/tools/objects/disc-elements/sheets.py` on the branch `cloud/disc-elements`; the design note is `photoreal/docs/objects/disc-elements.md` there. Discs are flat sheets on purpose: these sheets compare **what the gas is made of**, not how a disc looks (that is `cloud/disc-volume`). "By eye" is colour from the computed spectrum; other bands use one tint.

| File | Shows |
|---|---|
| `donors-hole.png` | One disc round a 1e5 solar mass hole (30% of Eddington, spin 0.7) fed with hydrogen, helium, carbon-oxygen: by eye, ultraviolet, X-ray. Same exposure down each column |
| `donors-hole-difference.png` | The same, minus the hydrogen disc, in magnitudes. By eye almost nothing; X-rays clear |
| `donors-whitedwarf.png` | The same three feeds round a white dwarf, by eye and ultraviolet, with differences |
| `views.png` | Hydrogen and helium discs by eye: near, middle, far, in front of made-up stars bent by the hole |
| `iron-line.png` | Where the 6.4 keV iron line arrives across the disc for spin 0 and 0.998, how bright it is, and the summed line by spin and angle |
| `reflection.png` | X-rays sent back by cold surfaces of five mixes; the iron line as a telescope sees it |
| `spectra.png` | Smooth spectra of four discs by feed |
| `lines.png` | Dark visible lines by feed; double-peaked bright line by viewing angle |
| `outburst.png` | Ring equilibrium curves by feed: where discs flip between cold and hot |
| `engine-table.png` | Error of the 20 kB engine table and of a plain blackbody |

Known faults: faint broad rings in helium close-ups are model noise of about 0.1 mag. Spectra just above 13.6 eV and X-ray colours (no Compton exchange, no hot corona) are not to be trusted. Line strengths assume thermal gas. Black backgrounds in `donors-*` are deliberate, so that brightness can be compared.
