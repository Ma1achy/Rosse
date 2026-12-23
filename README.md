# Planet elements: pictures

Drawn by `photoreal/tools/objects/planet-elements/` on `cloud/planet-elements`. No picture uses a painted colour: every pixel's colour, and every map, comes from the same list of minerals at that place. All worlds are generated; none is a map of a real body. Scales are shares by mass. The carbon and metal worlds are theory: nobody has seen one.

True-colour pictures: ten bands of light, one exposure, lens glare of 4.5 % and a film-like curve. The star field has true brightness against sunlit ground, so only a few stars show. "Colour raised N times" means each pixel's colour ratio to the disc's mean colour is taken to the power N, with brightness untouched.

| Picture | Shows |
|---|---|
| [moon](moon.png), [moon-raised](moon-raised.png) | Moon-like globe in true colour, and with colour raised 7 times. Blue seas are rich in titanium, brown ones poor. |
| [moon-elements](moon-elements.png) | The same globe: true, raised, iron, titanium, oxygen, aluminium, thorium, magnesium. |
| [moon-instruments](moon-instruments.png) | The same globe through twelve instruments: band ratios and iron and titanium as Clementine mapped them, near-infrared bands, thermal infrared, X-rays, gamma rays, neutrons, radar. |
| [crater](crater.png), [crater-elements](crater-elements.png) | A 46 km crater on the shore of a sea. It broke through the lava and threw light highland rock over it; the lava layer shows in the far wall. |
| [mercury](mercury.png), [-raised](mercury-raised.png), [-elements](mercury-elements.png) | Mercury-like. Dark spots hold graphite from a floated first crust, dug up by craters. |
| [mars](mars.png), [-raised](mars-raised.png), [-elements](mars-elements.png), [mars-gamma](mars-gamma.png) | Mars-like. Dust, basalt, clays, sulphate beds in the rift; ground ice seen by neutrons. |
| [ice](ice.png), [-raised](ice-raised.png), [-elements](ice-elements.png) | Icy moon: frost, salts, acid hydrate on the trailing side. Cracks are the older shapes of `planet-surfaces`. |
| [sulphur](sulphur.png), [-raised](sulphur-raised.png), [-elements](sulphur-elements.png) | Io-like: sulphur plains, sulphur dioxide frost, red rings of short-chain sulphur, dark silicate lava. |
| [carbon](carbon.png), [-raised](carbon-raised.png), [-elements](carbon-elements.png) | Theory. Graphite crust, frozen tar seas, organic frost, bright belts of diamond and carbide. In truth nearly black: reflectance about 5 %, shown at a long exposure. |
| [metal](metal.png), [-raised](metal-raised.png), [-elements](metal-elements.png) | Theory. Metal ground, dark iron-sulphide seas, pale remains of a mantle on the heights. |
| [asteroids](asteroids.png), [asteroids-own-exposure](asteroids-own-exposure.png) | Classes S, C, X, V, E, D, A. First at one exposure, so the true difference in darkness shows; then each at its own. |
| [cheap-setting](cheap-setting.png) | Four rocks a pixel against all eight, and the difference 30 times. |

Linear light (ten bands a pixel, 100 MB a globe) is too large to store here; `finals.sh` makes it again, bit for bit, from the seed.

`rounds/` holds sheets from each round, first to last.

## Rounds: what was wrong, what changed

| Round | Worst faults | Cause fixed |
|---|---|---|
| 1 | Lava pond in every crater; flat Mercury; Vesta a lump | lava now needs thin crust and a low region; bodies have their own figure |
| 2 | No rays; no dark ground on Mars; blotches of frost | long rays from young craters; dust cover rule; frost tied to cold and height |
| 3 | Cliffs along shores; hard ring round each rayed crater | lava surface now follows its own level; ray start faded |
| 4 | Seams in gamma maps; Mars maps seen through air; sulphur on Mercury backwards | apron on the maps; probes skip the air; sulphur follows what hot melts dissolve |
| 5 | Thorium 4 times too low; Martian iron too high | bulk chemistry corrected against measurements |
| 6 | A basin younger than its sea; beaded rays; pale sand on Mars | great basins are older than the lava; finer streaks; dark olivine sand |

## Target list

From memory of spacecraft pictures; this session could open none. "Shown" is our own judgement.

| Feature | |
|---|---|
| Moon brown-grey, with small colour differences | shown |
| Seas of several shades with sharp flow fronts | shown |
| Seas filling round basins and lapping round old craters | shown |
| Bright rays, bluish in ratio pictures | shown |
| Ratio picture: red highland, orange and blue seas, cyan young craters | shown |
| Thorium gathered in one province and round one basin | shown, about 40 % too weak |
| Iron in two separate peaks | shown |
| Dug-up rock of another kind round craters, layers in walls | shown |
| Mercury: low contrast, dark graphite rock, long rays | shown |
| Mars: strong dark regions against bright dust | partly: too pale through the borrowed haze |
| Io: pale yellow and white, red ring, orange poles, black vents | shown; vents too small |
| Red-brown Europa-like bands, dark against ice | partly: too grey |
| Wrinkle ridges in arcs, sinuous channels in the seas | not shown |
| Real star field behind | shown, at true and therefore faint brightness |
| Motion and change of scale without a pop | not tested |
