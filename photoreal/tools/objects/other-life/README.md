# other-life

Living things on other chemistries: the table, the kinds, their places, and the tracer that draws them. The document is `photoreal/docs/objects/other-life.md`.

    cd draw && cargo build --release && cargo test --release && cd ..
    node --test tests/other.test.ts
    node run.ts out slag at=close size=1600x1000 spp=40        # places: slag brim clang tallow pan dusk press moor; at: wide stand close
    node run.ts out slag at=close band=heat heat=420,720       # visible, near or heat
    ./rough.sh out "kiln brim" "1 2 3 4" spp=16                # one rough form a seed
    node clip.ts out/walk walk clang at=stand frames=72        # frames of a clip; join with ffmpeg
    node cost.ts                                               # faces and bytes at each level

| File | Holds |
|---|---|
| `chem.ts` | the table of chemistries, solvents, `fit()` and `living()` |
| `places.ts` | places as numbers, two of them dead |
| `kinds.ts` | rows of number ranges, `plan()`, `near()`, `grow()`, substances |
| `matter.ts` | substances as rules from wavelength |
| `bodies.ts`, `land.ts` | skin over bones, sails, ground, stones, smoke |
| `scenes.ts`, `views.ts`, `sky.ts` | places with their life, sheets, light |
| `../life-core/accrete.ts` | growth of hard parts, for every job to use |
| `draw/` | the tracer; shares its scene file, ray tree and filter with `living-ground/draw` |

**To offer a new kind:** add a row to `CHEMS` if the chemistry is new, a place to `SITES`, and a row of ranges to `NICHES`. No code in `grow()` should need to change.
