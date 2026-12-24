# Records of star life

Plain JSON, one file for each kind of thing. A record and its seed give the same thing everywhere. `ranges` says which numbers may slide and how far; `parts` says which hang together and can be lent as a group.

| File | Records | Grown by | Good as a base for |
|---|---|---|---|
| `shells.json` | `astrophage` (the designed cell), `young`, `old`, `lantern` | `shell.py`: `whole`, `dividing`, `broken`, `flake`; `relative`, `blend`, `lend` | seeds, spores, armoured eggs, husks, worn metal balls, small moons of ice |
| `hunters.json` | `taumoeba` (the designed predator), `netter` | `hunter.py` | anything soft: amoebae, slime, coral polyps, clear jellies |
| `blooms.json` | `bloom` (the designed infection), `laced` | `infected.py`: `Mat` | algae, oil, foam, lichen on a globe, soot on ice |

The infection itself (who, when, how far) is not a file: it follows from the seed through `rules.ts`. Its laws and their numbers are one table there, `LAW`.
