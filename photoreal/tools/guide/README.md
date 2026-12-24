# Tools of the guide

The code is in `src/guide`; the document is `docs/field-guide.md`. The working page: `npx vite`, then `/tools/guide/`. The rest, from `photoreal/`:

    npx esbuild tools/guide/NAME.ts --bundle --platform=node --format=esm --outfile=NAME.mjs && node NAME.mjs ...

| File | Does |
|---|---|
| `index.html`, `page.ts`, `scene.ts`, `book.css` | The book and a stand-in camera that counts its own pixels. Keys: arrows, space shoots, B band, N night, L long exposure, Enter down, Backspace up, X next star, G guide |
| `pages.ts` | Pages as they come, for judges: number, voice, from, layer, `--facts` for the record beside each |
| `places.ts` | The places of 100 worlds as they come |
| `norms.ts` | Makes `src/guide/layers/norms.json`: what 600 other worlds have. Run again when the maps change |
| `numbers.ts` | Counts over 1,000 systems; four parts at once, then `join` |
| `check.ts` | Fills every shape of the bank against generated records and lists what breaks or never fits (`--never`) |
| `shots.mjs` | Pictures of the page |
