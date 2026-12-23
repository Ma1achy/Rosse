# Pictures of the dark matter view

Drawn by the renderer on branch `cloud/dark-matter-view`, on a software graphics adapter, 1600 x 1000. **Every picture is a model.** Dark matter is inferred from gravity, never seen; the words and the scale are part of the view. How to switch the view on is in `photoreal/docs/objects/dark-matter.md`, section 0.

The visible light in the mixed and light-only pictures averages 2 or 3 of the renderer's 16 passes, so it is a little noisier than a settled frame.

| File | What it shows |
|---|---|
| `mw100-light`, `mw100-mix`, `mw100-dark` | A Milky Way from 100 kpc: only light, both, only dark matter |
| `mw500-light`, `mw500-mix`, `mw500-dark` | The same from 500 kpc. Each small galaxy sits in its own halo; most clumps have no stars |
| `edge-mix`, `edge-dark` | Edge-on. The halo is only a little flattened |
| `sun-mix`, `sun-dark` | From the Sun, 100 degrees wide |
| `group-mix`, `group-dark` | The galaxy and its neighbours, with threads between them (web scale) |
| `dwarf-giant` | The Large Magellanic Cloud's halo in front of the Milky Way's |
| `cluster-mix`, `cluster-dark` | A cluster of 6e14 suns with a group falling in |
| `collision` | Two clusters after passing through each other. Hot gas, in amber, lags behind |
| `merger` | Two merging galaxies, with their hot gas between them |
| `web` | 20 Mpc deep and about 80 Mpc across |
| `trail` | The change from the smooth halo behind the companion. Not a mass scale |
| `squared` | Density squared, which picks out clumps. Not mass |
| `rotation-curve` | The Milky Way's rotation before and after the halo correction, with measurements |
| `flight.mp4` | From the disc out to the whole halo, 960 x 600 |
| `rounds/` | Earlier rounds and what was wrong with them |

## Rounds

1. The colour map had a false ring where its violet saturated. The view from the Sun was washed out.
2. Haloes in the web sat like beads on a string. Hot gas turned the collision pink-white. The trail was far too strong.
3. Haloes were scattered through the web and gas got its own amber. Satellites still drowned the trail mode.
4. The trail was cleaned up, and bodies were split into core and skirt for speed.
5. Automatic exposure turned the empty sky grey and burned out the galaxy. A fixed exposure cured both.
6. Dimming the dark matter turned bright cores grey. It now steps down its own colour scale.
7. Opened in the app from the Sun, the fixed exposure burned white. The exposure now follows the distance from the galaxy.
