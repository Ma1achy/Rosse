# dinosaurs

Dinosaurs as science knows them, their ages and their last day, and six imagined kinds that answer the same questions elsewhere. Document: `photoreal/docs/objects/dinosaurs.md`. No imported models, scans or photographs.

    cargo build --release            # here, in ../body and in ../living-ground/draw
    ./place.sh hell-creek 'middle=[20,45]'     # ground, plants and river of a place (ages.ts, elsewhere/worlds.ts)
    ./shot.sh casts/hell-creek.cast hell-creek # one picture into out/
    ./finals.sh  ./nears.sh  ./bands.sh        # every finished view with its words
    ./impact.sh 150                            # the last day, 150 s after
    ./film.sh casts/walk.cast f-walk 4.5,24    # a clip
    python3 measure.py                         # bodies against published numbers
    python3 elsewhere/laws.py                  # what the imagined bodies can bear, eat and shed
    python3 elsewhere/relatives.py             # one design, eight seeds, one mix

Places and the `middle` they are built with: hell-creek [20,45], hell-creek-south [10,15] with open=0, jurassic-plain [40,30], jehol-lake, nesting-ground, old-rock [13,5], w34-river [44,58], w30-stones [10,16], ossar-town [-10,40].

Tests: `cargo test --release`; `node --test clock.test.ts nods/nods.test.ts`; `node --test --import ./ages.ts elsewhere/houses.test.ts`; `python3 impact.py test`; `python3 elsewhere/laws.py test`; `python3 sounds.py test`.

| File | What |
|---|---|
| `records/*.body, *.coat` | bodies and skins of our Earth; `person.body` for scale |
| `elsewhere/draft.py` | makes the six imagined records; then `level.py` puts the soles on the ground |
| `elsewhere/houses.ts, ossar.json, worlds.ts` | the thinking people, their houses, their settlement, the worlds |
| `src/hide.rs, plume.rs, bones.rs, props.rs, cast.rs` | skin, feathers, skeletons, nests, casts |
| `clock.ts` | which age, who lived, what lies in the rock |
| `impact.py` | the last day by distance and time |
| `heat.py` | the thermal infrared |
