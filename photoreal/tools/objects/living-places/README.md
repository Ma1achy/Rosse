# living-places: whole places from their causes

Design, sources, checks, costs and faults: `photoreal/docs/objects/living-places.md`. Pictures: branch `cloud/living-places-images`. Node 22.18 or later, no packages; Rust for the drawing programs; Python with NumPy, Pillow and SciPy for the film step; ffmpeg for clips. Plants, their light and the path tracer are those of `../living-ground`; land, climate and orbit views those of `../planet-climate`.

```
(cd ../living-ground/draw && cargo build --release); (cd ../planet-climate && cargo build --release && ./make.sh terra && cat ../living-places/sites.txt)
export KEEP=/some/scratch/folder                      # grown trees are kept there between runs; may be thrown away
node run.ts OUT meadow,river size=800x500 spp=8       # any place of places.ts and more.ts
JOBS=2 ./batch.sh OUT "taiga bog winter" size=1600x1000 spp=9
node clip.ts OUT wind 0 96                            # or insects, rise
./orbit.sh OUT                                        # six places from 400 km
node field.ts                                         # counts a hectare against published ranges
node cost.ts meadow,canopy                            # what a frame at 3024 x 1890 shows, as counts
node scout.ts alpine                                  # where to stand in a piece of solved land
node --test tests/*.test.ts
```

| File | Holds |
|---|---|
| `cause.ts` | what a place is; how closed, how many, how thick, how much dead wood and litter follows |
| `points.ts` | even chance, clumps round mothers, gaps by a power law; the field measures of clumping |
| `stand.ts` | a wood: canopy, competition, gaps, young, bushes, snags, fallen trunks, light on the ground |
| `carpet.ts` | ground plants: one by one, then in squares, split where a shore cuts them |
| `far.ts` | squares of the same trees to the horizon |
| `land.ts`, `skin.ts` | relief near and solved land far; one sheet of ground; bare rock |
| `between.ts` | litter, sticks, trunks in stages of rot, stones, paths, dung, heaps, shells, feathers, webs |
| `moving.ts` | midges, butterflies, bees, dragonflies, fireflies, birds, seeds, pollen, falling leaves, rings on water: functions of time |
| `places.ts`, `more.ts` | the places, their seasons, hours, weathers and viewpoints |
| `build.ts`, `run.ts`, `batch.sh`, `clip.ts`, `film.py` | a scene from a record; pictures and clips |
