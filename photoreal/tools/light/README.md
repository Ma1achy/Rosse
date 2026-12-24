# light: one package for every picture

Light, sky, weather, air, water, lamps, film, and the choice of hour, weather, lens and place to stand. No other folder should hold a second one. The engine's side of the same rules is on branch `cloud/engine-light`. Why it is so, sources, numbers, faults: `photoreal/docs/objects/light-everywhere.md` and `cinematic-light.md`.

```
(cd ../objects/living-ground/draw && cargo build --release)      # the ground tracer; Rust, no packages
python3 picture.py THING.scene OUT                               # nothing else needed: hour, weather, view and exposure are chosen
python3 picture.py S.scene OUT view=S.view                       # the maker's own camera kept, only hour and weather chosen
python3 picture.py S.scene OUT thing=x,y,z,hx,hy,hz lat=52 decl=-15 skies=clear,storm n=3 sheet=1 size=1600x1000 spp=24
python3 -m pytest tests                                          # NumPy, SciPy, Pillow
```

From Python: `from picture import picture; picture(tracers.Living('S.scene'), Thing(at, size), 'out/name', Place(lat=52))`. It writes the picture and `name.json`: eye, look, lens, sun, sky, exposure and scores, which a saved scene can hold.

**The default is not noon.** A maker who names nothing gets a low sun from the side or behind the thing, on the sun's own path for that latitude and season. A sun behind the camera, or higher than 38 degrees, is never tried on the ground.

| File | Holds |
|---|---|
| `film.py` | the developing step: exposure for the lit thing, lens glare, film curve that keeps hue, daylight balance, grain. `lift` stays 0. `FILMS` has `ground` and `space` |
| `lut.py` | the same curve as a small table for a shader |
| `choose.py` | thing + place -> hours, weathers, stands, lenses tried on drafts, scored, best few |
| `tracers.py` | how each tracer is asked; `WEATHER`, the skies by name. A new tracer is one class of two members |
| `picture.py` | the one call |
| `rs/sky.rs` | clear air: gas, haze, many scatterings; day to dusk |
| `rs/cloud.rs` | broken cloud as a body: seen, mirrored, and between sun and land; `moment` waits for the gap |
| `rs/water.rs` | waves of measured steepness, the net on the bed, exact mirror share |
| `rs/lamps.rs` | lamps: one asked for all, unbiased; `shining()` in the tracer finds all that glows in a scene |
| `example.ts` | a tower with a lantern to try it on |

Rust files are compiled in by path (`#[path = ".../tools/light/rs/sky.rs"] mod sky;`) and need only a `m` module with `V`, `Rng`, `mix`, `sat`, `smooth`, `noise`, `fbm`. Air with traced shadows is `lit.rs` beside the tracer, since it must ask the tracer what blocks the light.

View keys of the ground tracer that turn all this on: `shaded 1`, then `haze`, `fog`, `patch`, `clouds`, `moment`, `waves`, `level`, `sun2` and `star2`, `lamps x y z r red green blue ...`, `off n ...` to leave an effect out for a proof sheet.
