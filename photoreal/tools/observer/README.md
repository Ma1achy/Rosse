# Observer tools

The live renderer with the camera's own motion and one hole. Design and numbers: `docs/objects/live-observer.md`.

## Time it on a real graphics card

Software WebGPU gives no real timing, so this has not been run here. On the machine to be measured, from `photoreal/`:

```sh
npm ci
npx playwright install chrome          # only if Chrome is not installed
HARDWARE=1 LIVE_DIR=/tmp/live node tools/observer/live.mjs 1512 945 &   # wait for "ready"
node tools/observer/send.mjs tools/observer/time.js '{"size":[3024,1890],"frames":60}'
node tools/observer/send.mjs stop
```

- Close other programs that use the GPU, plug the laptop in, and keep the window in front.
- It prints one row a case: all off, boost only, boost with colour and brightness, a hole that fills the view, a hole 100 px wide, and all off again. The two "all off" rows show how steady the machine is.
- `frame` is the GPU time from the first pass to the last; `march`, `points`, `scene` and `deposit` are its parts. All are medians in milliseconds over `frames` frames with the camera turning, so every frame marches. What an effect costs is its row minus "all off".
- Aims: 0.3 ms for the boost, 4 ms for a hole that fills the view.
- `"timestamps": false` in the answer means the browser gave no GPU clock: start Chrome with `--enable-dawn-features=allow_unsafe_apis`.
- The first run of each case compiles its shaders; those frames are not counted.

## Draw and film

```sh
LIVE_DIR=out node tools/observer/live.mjs &       # software WebGPU; SAMPLES=4 for drafts
node tools/observer/send.mjs tools/observer/shot.js '{"name":"ring","size":[1600,1000],"eye":[4.5,-3,2.2],"to":[0,0,0],"fov":50,"D":25,"off":[4,3]}'
```

`page.js` lists what a view takes. `tools/observer/film.js` draws numbered frames of the two films, and `check.py` compares neighbouring frames.
