# Tools of names and search

The code is in `src/names`, `src/search` and `src/contents`; the document is `docs/names-and-search.md`. Run from `photoreal/`:

    npx esbuild tools/names/NAME.ts --bundle --platform=node --format=esm --outfile=NAME.mjs && node NAME.mjs ...

| File | Does |
|---|---|
| `million.ts` | A million names, each read back and checked. Arguments: part, parts |
| `same.ts` | How many objects share a name, and how far a bare name leads |
| `bits.ts` | Bits and signs of real addresses, level by level |
| `time.ts` | Time and memory of searches. Arguments: a group of questions |
| `sheet.ts`, `sheet.mjs` | The sheet of sample names, as text and as a picture |
| `index.html`, `page.ts` | A bare page to try a search: `npx vite`, then `/tools/names/` |
