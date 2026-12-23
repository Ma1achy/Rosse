# Planet air: pictures

Made by `photoreal/tools/objects/planet-air/draw.py` on `cloud/planet-air`; design in `photoreal/docs/objects/planet-air.md` there. 1600 x 900, full colour. **All are computed; no photograph is used or pasted.** No real photograph could be opened in the session that made them, so the comparison with the real sky rests on published descriptions and numbers.

Light is linear and spectral (16 wavelengths), then: glare on everything, daylight white balance at 5500 K unless stated, one film curve, colour deepened by 18 % as cameras do. Exposure is set for each scene. Land, sea, cirrus and globe clouds are stand-ins for other jobs. Night glow is a flat stand-in.

| Picture | Shows |
|---|---|
| `sunset.mp4` | a whole sunset, star from 7 degrees up to 11 below, 7 seconds; still cloud and sea, camera adapting |
| `noon`, `golden`, `sunset` | sun at 55 (behind the camera), 7 and 0.4 degrees |
| `dusk2`, `dusk4`, `dusk6`, `dusk10`, `night` | sun 2, 4, 6, 10 and 19 degrees below the horizon |
| `belt`, `alpenglow` | opposite the sun: pink band over the planet's shadow; last light on the range |
| `volcanic` | purple light, ten times the usual high acid haze |
| `valley` | dawn fog with mountain shadows across it |
| `smoke`, `dust` | thick wood smoke; desert dust |
| `low-sun`, `flash` | the flattened sun; thin green rim. Exposed for the disc |
| `halo`, `rainbow`, `glory` | plate and random ice; 0.32 mm rain; 8 um cloud drops round the antisolar point |
| `limb-day`, `terminator`, `limb-dusk`, `backlit`, `globe` | from 410 km, from 30,000 km with the sun behind, from 17,000 km |
| `mars-*` | noon, blue sunset, from 320 km |
| `titan-*`, `venus-*` | ground and above. Venus's upper view is at 74 km, inside the top haze |
| `hydrogen*` | theoretical: ten bars of hydrogen |
| `red-dwarf`, `red-dwarf-adapted` | Earth's air under a 3000 K star, to a daylight camera and to an eye used to it |
| `comet` | dust round a 4 km nucleus, with its shadow |

`rounds/` keeps a sheet from each round, with the faults of its time.

**Known faults:** globe clouds torn into even scraps with hard edges; Titan paler than in true-colour spacecraft pictures; fog without billows; glory and second rainbow faint; near ground blurred; stars barely seen in `backlit`; a slight teal tone high in `golden`, which the full spectrum also gives; the brightest cirrus in `dusk2` is blown out.

`linear/`: five scenes as linear sRGB light at half precision, stored as cd/m2 divided by 16 and cut at 1e6 cd/m2 (only the sun's disc is brighter). The rest can be made again with `draw.py`.
