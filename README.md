# Moving observer: pictures and clips

Design: `photoreal/docs/objects/moving-observer.md` on `cloud/moving-observer`. Code: `photoreal/tools/objects/moving-observer/`.

Every view follows one rule: a pixel looks in some direction and its light arrives with a frequency ratio g. Light is linear until the end; then the glare of an eye and a daylight film curve are applied, with exposure set per picture unless it says otherwise. Colours are eye colours, never invented ones. The brightest 8,785 stars are real (Hipparcos). Fainter stars, the galaxy, the sky's dust and the planet are made up.

## Sheets

| File | Shows |
|---|---|
| `flight-ladder` | looking ahead at 0, 0.5, 0.9, 0.99, 0.9999 c; left: exposure set for each, right: the exposure used at rest |
| `switches` | aberration, colour and beaming turned off one at a time, all off, all half on, at 0.8 c |
| `beacons` | a floor of lamps flashing together: with light's travel time each flash is a ring, without it all agree |
| `planet-abeam` | the planet when it *appears* square to the flight. The faster the ship, the more of the rear side shows. At 0.9 c the eye sees ultraviolet: ozone's steep edge makes the bands of colour |
| `planet-ahead` | flying straight at it. 0.4 c: leaves shine in their infrared. 0.96 c: a 3 to 5 um view, half sunlight, half its own warmth. 0.9935 c: 7 to 12 um, night side as bright as day, cold cloud tops dark. 0.9999 c: a blank glowing ball |
| `hole-four-ways` | one place (r = 5 GM/c2, spin 0.95), four ways to be there |
| `warp-bridge` | from inside a warp bubble; above c a black cap opens behind |

## Views (1920 px wide)

- `flight-ahead-*`, `flight-behind-*`: 90 degrees wide.
- `whole-sky-*`: the full sky, flight direction in the middle. Glowing gas forms coloured arcs at fixed angles.
- `spot-ahead-gamma*`: the small spot ahead, enlarged. Gamma 22 and 71: the Galaxy's dust glow and infrared gas lines. Gamma 400: the microwave background appears as an orange glow. Gamma 1500: it outshines all else.
- `galaxy-*`, `galaxy-low-*`: a spiral at rest and at speed. Gas clouds change colour with their angle to the flight.
- `hole-*`, `warp-*`: single frames of the sheets above. `warp-passing-*`: a bubble going past a camera at rest. At 2 c the dark part on the left is its second image, running backwards.

## Clips (1280 x 720)

| File | Shows |
|---|---|
| `clip-speed-up` | rest to 0.9999 c, looking ahead |
| `clip-galaxy-pass` | past the spiral at 0.7 c |
| `clip-planet-pass` | past the planet at 0.6 c, camera held on it |
| `clip-let-go` | lowered beside a hole without spin from r = 9 to 4, then dropped to the edge. The hole *shrinks* at the moment of letting go: that is aberration |
| `clip-hand-over` | 0.9 c, braking to rest, then a bubble raised to 3 c, with no jump |

`linear/`: the same views before glare and film, half size, `xyz * scale` in cd/m2 (CIE XYZ). `rounds/`: small pictures of the working rounds.

## Target list, marked on the final views

| # | Feature | Shown? |
|---|---|---|
| 1 | stars crowd towards the flight direction | yes |
| 2 | stars ahead bluer, behind redder and fainter | yes |
| 3 | no smooth rainbow of stars | yes |
| 4 | coloured arcs from emission lines | yes |
| 5 | dust glow ahead near light speed | yes |
| 6 | microwave background ahead | yes, from gamma about 200 |
| 7 | brightness range beyond any one exposure | yes, `flight-ladder` right side |
| 8 | dark, threaded dust clouds along the Milky Way | partly; clouds are too rounded |
| 9 | spiral arms with knots, lanes on the inner edge, pink gas at rest | yes; spurs weak |
| 10 | gas clouds with sharp inner structure close up | no; they are soft blobs |
| 11 | planet: thin air rim, streaky clouds, dark sea, turning at speed | yes; clouds lack tall relief |
| 12 | hole: thin rings at the edge, sky swept round, uneven colour in orbit | yes |
| 13 | bubble: smooth bending at the wall, black cap, red rim | yes |
| 14 | light takes time | yes, beacons |

Weakest: gas clouds close up, the plain look of the planet in deep infrared, and black space above the galaxy, which is honest but bare.
