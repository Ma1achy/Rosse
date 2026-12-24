# Settlements

People on the land: ways, fields, plots and the plans of settlements, grown by history on our own solved land. Design, sources, checks, costs and faults: `photoreal/docs/objects/settlements.md`. Pictures: branch `cloud/settlements-images`.

Node 22.18 or later, no packages; Rust for the drawing tool of `../living-ground`; Python with NumPy and Pillow for the film step; ffmpeg for clips; Playwright only to turn plans into pictures.

```
(cd ../living-ground/draw && cargo build --release); (cd ../planet-climate && cargo build --release && ./make.sh terra 256)
cd ../planet-climate                                              # the solved land these regions lie on, 2 to 4 minutes each
node site.ts out/terra 256 -19.4745 40.437 out/terra/bay.site
node site.ts out/terra 256 -27.19 28.04 out/terra/dryvale.site
node site.ts out/terra 256 -52.0 -8.3 out/terra/wethills.site
cd ../settlements; export KEEP=/some/scratch/folder               # grown regions and trees are kept there; may be thrown away
node five.ts five.svg && node shot.cjs five.svg five.png          # one region at five dates
node why.ts bay                                                   # why each place stands where it does
node plots.ts out.json bay 0 1300                                 # plots and works for a builder: land, place, year
node shoot.ts OUT lane,canal size=800x500 spp=5                   # any view of views.ts
node clip.ts OUT years 1000 2020 12 && python3 clip.py OUT years 5
node clip.ts OUT dive 264 && python3 clip.py OUT dive 1
node --test tests/*.test.ts                                       # tests of grown regions are skipped without the solved land
```

**Two interfaces others build on**, both version 1: `people.ts` with `records/` (the record of a people; `records/index.json` lists them) and `plot.ts` (plots and works; `example-plots.json` was written by hand). Add optional fields, never change what a field means, and raise the version if you must. `builder.ts` turns our plot into the plot of `../buildings`.

What each file holds is in the document, section 2.
