# relativity-2: pictures and clips

Design: `photoreal/docs/objects/relativity-2.md` on `cloud/relativity-2`. Code: `photoreal/tools/objects/relativity-2/`.

**Start with `clips/fall-no-spin-gas.mp4` and `clips/fall-no-spin.mp4`, then open `live.html`.**

`live.html` (13 MB, one file, any browser with WebGPU): fly the fall yourself, drag to look round, slide each effect off, choose reference, default or cheap. It shows the graphics time where the browser allows, so it also answers the open question of speed. It was run only in software WebGPU here. It has no gas, and star edges and the rim of the dark are not smoothed.

Every picture is linear light, then glare from the true brightness (light just outside the frame included), then a daylight film curve. Exposure is set per picture; in clips it follows with a lag. The brightest 8,785 stars are real; other stars, the galaxy, the gas, the planet and the station are made up.

## Clips

| File | Shows |
|---|---|
| `fall-no-spin` | one fall from 20 horizon radii to 0.008, camera looking in, sideways, straight out and back to the ring. Even steps in ln r, so the end is slowed more and more |
| `fall-no-spin-gas` | the same with very thin glowing gas. The gas is chosen that thin so that stars show beside it |
| `fall-spin-0.9-fed` | spin 0.9 with a full disc, to just above the inner horizon. The disc hides the stars, as it would. Past there the vacuum answer is not to be trusted |
| `fall-on-and-off` | left: as the falling eye sees it. Right: own-motion effects off, sky only bent. Each side has its own exposure |
| `pass-planet-0.9c` | shape only, with colour, with beaming, all together |
| `pass-planet-0.99c`, `pass-station-0.9c`, `pass-station-0.5c` | single passes, all effects on |
| `rocket-bubble-travel` | ahead, sideways, behind: rocket to 0.9 c, effects slid off, bubble (hypothetical) to 10 c, effects slid off, plain travel at 10 c. "Behind" may be exposed up to 30,000 times longer than "ahead"; above c it is truly black |

## Sheets (single frames in `views/`, 1920 px)

`fall-no-spin`, `fall-no-spin-starving`, `fall-spin-fed`; `whole-sky` (hole in the middle, straight out at both ends); `ways-to-fall` (from far, dropped close, orbit then plunge); `switches-near-a-hole`; `pass-planet`, `pass-station`, `pass-star` (rows 0.5, 0.9, 0.99 c); `planet-*`, `station-*` (the four combinations); `two-ways` (flying camera against flying thing: same thing, different stars); `moon`; `warp`.

With the effects off the hole looks **larger** outside. That is right: a camera that hovers sees it larger than one that falls.

`linear/`: fall and whole-sky views before glare and film, half size, `xyz * scale` in cd/m2. `rounds/`: small pictures of the working rounds.

## Target list, marked on the final views

| # | Feature | Shown? |
|---|---|---|
| 1 | nothing special seen at the moment of crossing | yes, tested for the gas |
| 2 | dark part grows to about half the sky, never closes over | yes |
| 3 | blue ring at the edge of the dark, red straight out | yes |
| 4 | ring thins to a line round the waist | yes |
| 5 | thin repeated rings from light that circles the hole | yes, `fall-no-spin-starving` |
| 6 | disc arched over the hole, near side brighter and bluer | yes |
| 7 | gas glowing inside the innermost orbit and inside the horizon | yes |
| 8 | gas with threads, clumps, sheared streaks | yes; soft and grainy at the thin upper edge |
| 9 | stars conserved where the sky is squeezed | yes, tested |
| 10 | ball round, markings turned, far side seen | yes |
| 11 | long straight edges bent | yes, station |
| 12 | colours from real spectra, not tints | yes, methane stripes, solar cells, own warmth |
| 13 | black cap behind the bubble | yes; its rim is so dim that it is seen only near c |
| 14 | a star passing | plain: too few surface marks to show it turn |

Weakest: grain at the gas's thin edge, a faint grey ring without small stars where the hole magnifies the sky most, green and violet patches from shifted gas clouds of the made-up sky, the bare star.
