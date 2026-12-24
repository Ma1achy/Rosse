# studio-worlds

Places as records, and the one maker that draws any of them with the shared tracer. Document: `photoreal/docs/studio/worlds.md`. Imagined life and people are off unless asked for.

```
(cd ../living-ground/draw && cargo build --release)      Python needs numpy, pillow, scipy, numba
node make.ts                                             stages.ts and atlas.ts -> records/*.json
node check.ts x                                          the atlas's checker, with the numbers of each place
node draw.ts OUT launder [stage=shape|colour] [size=960x540] [spp=16] [q=0.5]      q 1 and spp 48 for a finished picture
node draw.ts OUT wheeltide life=1                        with its life, when ../studio-life is there
node draw.ts OUT rimesun life=1 people=1                 and its people, when ../studio-peoples is there
./batch.sh OUT "launder rondel" spp=8                    two at a time
node mix.ts kin rondel 8 ; node mix.ts lend foreday rowel sky ; node mix.ts all
python3 sheet.py out.png "title" 4 480 name=file.png ...
node --test tests/*.test.ts
```

| File | Holds |
|---|---|
| `stages.ts` | land, colour, solids, air, sky, camera of each place, as data |
| `atlas.ts` | body, star, words, moment, smell, sound, composition |
| `stage.ts` | the maker; `fields.ts` land's words; `shapes.ts` solids; `marks.ts` what a standing thing does to its ground; `sky.ts` what hangs there |
| `guests.ts` | the door for life and buildings of the other two jobs |
| `airs.py`, `draw.ts`, `shape.py` | air for the solver, drawing, grey shapes |
| `ideas/` | 120 raw ideas, verdicts of the scientist and the twin hunter, words of the two judges |

A new place: copy the nearest entry in both files, `node make.ts`, `node check.ts`, draw it at `stage=shape` first.
