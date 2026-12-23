# Stars close up: picture sheets

Drawn on the CPU by `photoreal/tools/objects/stars-close/sheets.py` (branch `cloud/stars-close`; design in `photoreal/docs/objects/stars-close.md`). Visible-light pictures use colour computed from the model spectra. Extreme ultraviolet, X-ray, H-alpha, near ultraviolet, infrared and millimetre pictures are false colour. "Compressed" means the brightness scale is not linear.

**Approach, far to near:** `approach-1` point through a telescope; `2` small disc; `3` full disc; `4` active region from half a radius up; `5` spots and granules; `6` granules at a spot's edge; `7` low over the surface.

**Kinds:** `kind-01` Sun, `02` active K dwarf, `03` M dwarf, `04` fast A star (oblate), `05` O star, `06` red giant, `07` red supergiant, `08` white dwarf, `09` brown dwarf, `10` protostar, `11` metal-poor, `12` Wolf-Rayet wind, `13` luminous blue variable wind, `14` and `15` AGB star with dust shell in visible and infrared. Sheets 12 to 15 are computed at half size and enlarged.

**The Sun by band:** `sun-band-uv`, `-infrared`, `-halpha`, `-171`, `-193`, `-xray`, `-millimetre`; `sun-eclipse-maximum` and `-minimum`.

**Above the surface:** `loops-above-*` and `loops-limb-*` one active region; `loops-limb-halpha` spicules and a prominence; `ejection`; `field-lines` the procedural magnetic field.

**Company:** `binary-contact`, `binary-transfer`, `cluster-young`, `cluster-globular`.

**Checks:** `exposure` one scene at four exposures, then with the disc covered before the telescope; `curves` eclipse and Cepheid light curves, today's point light against a matched single star, and total light against size on screen.

**Known faults to look for:** white dwarf and O star are blank discs because nothing on them is large enough to see; the Wolf-Rayet picture has no emission lines; active regions are more regular than real ones; no 3D relief of cells at the limb.
