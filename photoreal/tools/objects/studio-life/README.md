# studio-life

Living things that are not animals with bones: covers, forests, sheets, foams, colonies, crowds and odd beasts. Each is a record; shared makers turn it into a body at a seed and a moment. All stand under `imaginedLife`, off by default. The document is `docs/studio/life.md`.

    (cd ../other-life/draw && cargo build --release)
    node --test tests/life.test.ts
    node run.ts ink OUT.png tub,jar mode=clay      grey bodies
    node run.ts kin OUT.png tub,jar                relatives by seed and a child of two
    node run.ts one OUT tub                        one in light on plain ground
    node run.ts place OUT setting:one              a finished picture
    node run.ts clip OUT upfall:one frames=192     numbered frames; join with ffmpeg

| File | Does |
|---|---|
| `life.json` | words, cause, energy, life, density of 124 kinds in 45 webs, with the corrected numbers |
| `things/*.json` | bodies: a tree of parts, their substances by wavelength, how numbers vary and swing |
| `places/*.json` | land from named fields, light, air, liquid, who stands where and how they move, cameras |
| `record.ts` | the record; `num`, `curve`; `kin` (another species), `cross` (child of two), `lend` (a part into another) |
| `grow.ts` | the makers |
| `place.ts` | land, sowing, whole-body motion, scene |
| `ink.ts`, `run.ts` | quick looks, tracer, clips |

## The record in short
`parts` is a tree. A part has `make`: `tube`, `sheet`, `turn` (an outline turned round an axis), `drop`, `flesh` (lines that melt together), `limb` (a leg to a planted foot), `foam`, `string`, or `none` (only holds others). `at` says how copies stand on the parent: `one ring disc hex patch ball along tip skin row`. `path` is the line it grows along. A number may be plain, or `{v, by, wave: [swing, seconds, turns later for each next one, turns later toward the tip], sharp}`. `stuffs` are laws of wavelength (reflect, let through, lose, scatter, metal, film), never screen colours; `why` says what makes the colour.

To add an ability put it into `grow.ts` with a name and a range. Do not branch on an id.
