# Training data for the volume denoiser

The renderer makes its own training pairs: what the live layered march writes, frame by frame, and the exact answer
at the last two frames. Everything goes through the app's own renderer; there is no second march.

| File | What it does |
| --- | --- |
| `scenes.mjs` | The scene list: galaxies, places to stand, bands, motions. A new subject is one new entry. |
| `data.mjs` | `plan`, `render`, `status`, `refresh`. Recipes, exact targets, inputs, and the check for stale pairs. |
| `session.mjs`, `render-page.js` | One headless Chrome on a built worktree, and the half that runs in the page. |
| `pack.mjs`, `pack-read.mjs` | Clip files: written under another name and renamed, with a checksum. |
| `dataset.py` | Loader, splits, unbiased loss, noise-corrected score, transport conditions. |
| `abstract.py` | Layered scenes that are no galaxy, with one or two dust materials, from a seed. |
| `learn.py` | `train`, `score`, `cover` (coverage table and contact sheets). |

    node data.mjs plan --set first --clips 100
    node data.mjs render --set first               # yields to everyone; --queue takes a place in the line
    node data.mjs refresh --set first --net b --start a     # after the renderer changed: render, train on, score, picture

Data live in `$LAB/tmp/bakeoff/training-data`, never in git. `render` may be stopped at any moment.

## What is stored

A **recipe** names the galaxy (preset, parameters, seed), the camera path, bands, redshift and opacities. A **target**
holds two independent halves of the exact average, and one exact march with fixed rays, the *print*. An **input** holds
the live march's four layers: dust column, own light and depth, every frame, with the cameras, and the live filter's
picture for comparison. The loader keeps an axis for materials, so a second absorber needs no new format.

Targets do not depend on the live march or the filter. Files carry a hash of the scene code and one of the march code.
When the first differs, the print is rendered again and compared: a clip that did not change keeps its target, one that
did moves to `old/` as a matched pair and is made anew. When the second differs the same check runs, and the input is
made again.

## Rules

- Whole galaxies belong to one split. The Milky Way preset and the benchmark scenes are not in the scene list.
- The network never sees a galaxy, a place, a band name or a brightness. Labels exist for splits and reports.
- Coverage is judged by transport: optical depth in band, opacities and their mix, where the light sits, overlap, motion.
- Targets are noisy. Logs, roots and absolute values of them are biased; use `dataset.loss` and `dataset.score`.
- Known faults of the renderer are taught as if real. Fix them there, then `refresh`.
