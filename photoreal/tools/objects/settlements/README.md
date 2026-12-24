# Settlements

People on the land: ways, fields, plots and the plans of settlements, grown by history on our own land. Node 22.18 or later, no packages. Work in progress.

| File | Holds |
|---|---|
| `people.ts`, `records/` | **the record of a people**, version 1: read by settlements, buildings, other peoples and builders in space. `records/index.json` lists what there is and what each is a good base for |
| `plot.ts` | **the interface to buildings**, version 1: `PlotFile` with plots and works (bridges, locks, tunnels, quays), and `Built`, what a builder says back |
| `example.ts`, `example-plots.json` | four plots and a bridge written by hand, to build against before the first settlement is grown |

Changing either interface: add fields, never change what a field means; raise the version if you must. If your people need something the record cannot say, add an optional field and list it at the top of your document.

`node example.ts` writes the example, `node --test tests/*.test.ts` runs the tests.
