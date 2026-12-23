# Object speed: runner, checks and timing

Design and results: `docs/objects/object-speed.md`. The shaders are `src/shaders/photometric/volume/object-*.wgsl`.

    node tools/objects/object-speed/timing.mjs          # on a real graphics card: open the address it prints
    cd tools/objects/object-speed
    python -m unittest test_object_speed.LayerT         # also BricksT, SheetT, SizesT, FewT, PathT, SmallT, JoinT; software WebGPU
    python count.py layer|bricks|sheet ; python ops.py  # reads, places, arithmetic
    python same_light.py                                # light over size
    python crowd.py                                     # 300 at once, marched
    python few.py disc turn                             # fewer rays: error, detail, crawl, ghost
    python small.py pop ; python small.py crowd         # cards against the march
    node check_timing.mjs                               # the timing page in software, from a folder with a space

| File | What |
|---|---|
| `objects.js` | records, stored maps, passes; used by the checks and the timing page |
| `pass.wgsl` | the object pass: tiles, several objects a ray |
| `check.mjs`, `check.html`, `run.py` | draw jobs in software WebGPU and hand the light to Python |
| `inputs.py` | runs the owners' branches at pinned commits for truth pictures and volumes (`.cache`, not kept) |
| `pack.py` | makes `data/` from them: disc records, half-size flow, bricks, shell map |
| `conv.py`, `try_jet.py`, `try_shell.py` with `shell_ref.cpp` | against the truth; need `inputs.py` first |
| `few.py`, `small.py` | fewer rays and small objects against the truth |
| `check_timing.mjs` | tests `timing.html` on a plain static server, or with `own` on its own |
| `sheets.py`, `pictures.py` | the sheets on `cloud/object-speed-2-images` and `cloud/object-speed-images` |

Needs Python 3.12 with NumPy, SciPy, Pillow (and Numba for `inputs.py`), Node, Playwright's Chromium, g++.
