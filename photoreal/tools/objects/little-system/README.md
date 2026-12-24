# little-system

A tribute to a well known rocket game, at real-life scale and with everything one sees our own: worlds, chemistry, people, rockets, flights, remarks. Document: `photoreal/docs/worlds/little-system.md`. Under `imaginedPeople`, off by default.

```
sh shared.sh                              # lays the shared makers beside this one, at fixed commits (not committed, never changed here)
./n --test tests/little.test.ts           # 21 tests, under a minute
./n table.ts                              # the worlds as numbers, with what is wrong with any
./n play/bake.ts                          # the 61 years before the clock's zero -> play/programme.json (the same file every time)
./n say/guide.ts 1e6                      # field guide pages, and the flight due after so many seconds
./n doc.ts                                # tables of the document, from the records
rustc --edition 2021 -O -o target/nbody nbody.rs; ./n table.ts goodness | target/nbody 1000 24      # does it hold together?
```

Drawing (offline): `pip install numpy pillow scipy`, then `cargo build --release` in `shared/body` and `draw`, `./n draw/faces.ts`, `sh people/cast.sh`, `./n draw/flight.ts SLOT out/fSLOT.txt`, `sh draw/shoot.sh NAME`. A clip: `little-draw film DIR` with few paths, one frame of the still scene drawn the same way and one with many, then `draw/clip.py`.

| Path | Holds |
|---|---|
| `record/layout.ts` | the layout as players publish it, numbers only |
| `record/worlds.ts`, `physics.ts` | our worlds, each change with its reason, all that follows, `faults`, and `system()` for the shared journey module |
| `record/chemistry.ts` | stuffs by wavelength, faces of the worlds, colours by spectrum, causes and how well they hold, elements |
| `record/landmarks.ts` | sights with place, size, cause and sum |
| `record/people.ts` | the Tupple and `HABIT.recklessness`, which can be lent |
| `play/rocket.ts`, `flight.ts` | a sound rocket, its slips, and one flight by mechanics |
| `play/programme.ts`, `bake.ts` | when, what for, what became of it, what was left |
| `play/needs.ts`, `transfers.ts` | kicks, windows, waits, whole paths |
| `say/bank.ts`, `say.ts`, `guide.ts` | the remarks, how they are fitted to facts, the pages |
| `people/`, `draw/` | the body record, poses, and the offline drawings |
