# The microwave background and the birth of light: pictures

Made by `photoreal/tools/objects/cmb/views.py` on branch `cloud/cmb`; design in `photoreal/docs/objects/cmb.md`. All from one seed (7), the same field `cloud/early-universe` grows galaxies from.

**True and raised contrast.** The real ripples are parts in 100 000, so an honest view of the wall is one flat colour. Pictures of the layer multiply every ripple by one number, called the gain. Far from the wall the light is infrared or radio; its wavelengths are scaled so that the mean sky looks like 2700 K (2500 K in `skim.png`). Both are ways of seeing, not what an eye would see. `ages.png` and the strips in `approach.png` are true colour.

| Picture | Shows |
|---|---|
| `ages.png` | The whole sky by eye at nine ages, lighting white, grey and black balls. True colour from the blackbody; the strip under each keeps one exposure |
| `wall-1200.png`, `wall-300.png`, `wall-110.png` | The layer from 1200, 300 and 110 Mpc. Gains about 3800, 5500 and 4200 |
| `skim.png` | Along the layer from 270 Mpc above it, out to its horizon. Mean sky shown as 2500 K |
| `inside.png` | In the fog, near the middle of the layer |
| `approach.png` | Nine stops from home to past the middle, with true colour and brightness under each |
| `approach.mp4` | The flight as a clip, no cuts |
| `true-contrast.png` | One view at gain 1 (the truth), 100, 700 and 3000 |
| `fullsky.png` | The whole sky without a galaxy. False colour |
| `fullsky-galaxy.png` | The same behind a disc galaxy at 100 GHz. False colour |
| `bands.png` | Nine survey channels, 30 to 857 GHz, with beam and noise. False colour |
| `patch.png`, `patch-polarised.png` | 16 by 9 degrees, every scale from the shared field; texture runs along the polarised direction. False colour |
| `cluster.png` | A merging cluster at 30 to 280 GHz and in X-rays: dark, gone, then bright |
| `quality.png` | Reference, default and cheap marches, with differences raised 30 times |
| `rounds/` | Earlier passes, small |
| `linear/` | Linear light of the five layer views, half size, 16-bit float, divided by the stated median; develop again with `eye.glare` and `eye.film` |
