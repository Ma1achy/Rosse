# planet-ocean pictures

Code and design: branch `cloud/planet-ocean`. 1600 x 900, four samples a pixel. Linear light, white-balanced, with 5 % lens glare and a film-like curve. `linear/` keeps the light before glare and film (Radiance RGBE, gzip), over the star's own irradiance. Sky and cloud are stand-ins.

**Judged against written descriptions only:** the network here refused every photograph site.

| Picture | Shows |
|---|---|
| `calm-boat`, `calm-cliff`, `calm-plane`, `calm-orbit` | light air: cloud images drawn out in glass, old swell, slicks |
| `breeze-boat`, `breeze-cliff`, `breeze-plane` | wind 7 m/s: short crests in groups, first white caps, glitter |
| `gale-boat`, `gale-cliff`, `gale-plane`, `gale-orbit` | wind 21 m/s, waves 7 m: breaking crests, foam rows |
| `hurricane-boat`, `hurricane-cliff`, `hurricane-plane` | wind 42 m/s, waves 12 m: streaks of foam, flying spray |
| `hurricane-orbit` | the sea under a hurricane with the cloud taken away: rough and dull all round, the smooth eye glints (a diagram more than a view) |
| `orbit` | glitter from 400 km: wind shadows and slicks around islands |
| `gust-front` | a gust front crossing a calm sea |
| `cross` | swell under a wind sea at another angle |
| `surf` | swell turning, breaking and running up a beach |
| `sunset` | glitter path |
| `ice` | broken pack ice |
| `titan` | methane sea on Titan (theoretical) |
| `strip` | straight down from 3 km, where a repeat would show |
| `tiers` | reference, default and cheap settings, with their differences raised 30 times below |
| `*.mp4` | three seconds each from the boat: calm, breeze, gale, hurricane (960 x 540, default setting; the calm one with smaller 256² tiles) |

- `repeat/`: old and new sea from straight above, 8 km long in two rows. The old one matches itself at 0.46 after 2.4 km, the new one nowhere above 0.025. `strip-new-one-tile` shows the new tiles without patches: the repeat comes back.
- `rounds/`: a sheet from each of eight rounds.
