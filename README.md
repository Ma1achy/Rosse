# Compact objects, third pass

Notes: `photoreal/docs/objects/compact-look-3.md` on `cloud/compact-look-3`. **New pictures are in `pass3/`**, their linear light in `pass3/linear/`, one sheet per round in `rounds3/`. The pictures in the top folder are the second pass; of those, the black hole views, the curtain (`polar_near`), the bursts (`burst_*`, `swell`) and `crab_wind` were not redrawn; the rest are replaced.

| Picture in `pass3/` | What it shows |
|---|---|
| `nova_mid`, `nova_near`, `nova_star` | dwarf nova in outburst: whole system, disc from above with two spiral waves, spotted companion |
| `donor_near` | granules swelling toward the companion's nose |
| `quiet_mid`, `polar_mid` | the same system in quiet; the magnetic white dwarf with its companion |
| `caps_mid`, `caps_grid`, `caps_near`, `caps_eye`, `pulse` | PSR J0030+0451: hot spot and crescent, lines drawn on the crust to show the bent far side, close, by eye, one turn |
| `young`, `spinning` | a young pulsar warmer at its poles; one-sided light at 620 turns a second |
| `column_near`, `column_mid` | accretion column; accreting pulsar inside its disc |
| `flare`, `flare_near` | magnetar's trapped fireball |
| `crab_far`, `crab_edge`, `crab_in`, `crab_xray` | pulsar nebula from far, at its edge, from inside, in X-rays |
| `nova_shell`, `nova_shell_near` | shell of an old nova |
| `cost-*` | default and cheap settings at 3024×1890, one ray a pixel |

No real photograph is shown or was compared: the network here cannot reach any.

---

# Compact look, second pass: pulsars, neutron stars and feeding binaries

Drawn on the CPU by `photoreal/tools/objects/compact-look/` on branch `cloud/compact-look-2`; design in `photoreal/docs/objects/compact-look-2.md`. Views are 1920 x 1080, 4 or 9 rays a pixel. Light stays linear until eye glare and a film curve are applied. "By eye" means real spectra; X-ray views show three bands as red, green and blue. Stars behind bright surfaces are shown far too bright.

| File | Shows |
|---|---|
| `nova_mid`, `nova_near`, `nova_star` | white dwarf system late in outburst: whole, over the rim, and with its spotted companion filling a third of the frame |
| `quiet_mid` | the same system between outbursts |
| `polar_mid`, `polar_near` | magnetic white dwarf fed along its field, no disc |
| `wide_mid`, `hole_mid` | black hole systems with a 2.6 day and an 8 hour orbit |
| `hole_ring`, `hole_near`, `hole_skim`, `hole_eye` | the inner disc from 70, 46 and 24 GM/c2: bent light, one-sided brightness; X-rays, and by eye |
| `crust_near`, `crust_mid`, `crust_far`, `crust_eye` | neutron star from 13, 60 and 400 km, X-rays, and by eye |
| `glitch` | heat from a slipped fault |
| `column_near`, `column_mid` | magnetic pole with an accretion column; the whole fed pulsar |
| `crab_far`, `crab_mid`, `crab_torus`, `crab_wind` | one pulsar and its nebula from 7 parsecs to 9 light cylinders; `crab_torus` is in X-rays |
| `nova_shell` | shell of a nova a century old |
| `burst_1`, `burst_2`, `swell`, `flare` | first-pass bursts, developed again |
| `settings` | reference, default and cheap cost settings, with differences raised 30 times below |
| `clips/hole.mp4` | 10 s: gas round the hole, 17 ms slowed 600 times for 8 solar masses |
| `clips/disc.mp4` | 10 s: a fifth of an orbit of the outbursting white dwarf system |
| `clips/dive.mp4` | 10 s: ten decades from outside the nebula to the pulsar's light cylinder |
| `rounds/` | every round with its faults, worse ones included |
| `linear/` | linear light at half size, float16, 1 = white level |
