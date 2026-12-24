# other-peoples

Six peoples that are not human: records, bodies, growth of settlements, buildings, scenes, other bands. Design and results: `photoreal/docs/objects/other-peoples.md`. Node 22.18 or later, no packages; Rust for the tracer; Python with NumPy, Pillow and SciPy for the film step.

```
(cd ../living-ground/draw && cargo build --release); (cd ../life-core/flesh && cargo build --release)
node run.ts out umbrel-door size=960x600 spp=8          # any view; band=heat or band=sound; year=N; left=N years since they went
node outlines.ts out/s.pgm && python3 label.py out/s.pgm out/s.json out/s.png "Title"
node plan.ts out/plan.json .3,.6,1 && python3 plan.py out/plan.json out/plans.png
python3 orbit.py out/plan.json out                      # from orbit, in light and in one other band
node --test tests/*.test.ts; node cost.ts; node kin.ts out/kin.pgm
```

| File | Holds |
|---|---|
| `peoples.ts`, `records/` | the record (that of `../settlements`, with a field `other`), the switch and its dials, mixing |
| `lands.ts`, `grow.ts` | ground and its fields; one history for every people; plot files |
| `shape.ts`, `forms.ts` | plain pieces; 31 makers of buildings, boats and cars |
| `makers.ts`, `dress.ts` | the six bodies; coverings, poses, things worn and carried |
| `raise.ts` | a town put on its ground, the ground changed by it |
| `scene-*.ts`, `views.ts`, `run.ts` | places and pictures |
| `bands.ts`, `band.py`, `orbit.py` | heat, sound, views from orbit |
