"""Cost against error of three settings of the full-screen hole view, from the 64-bit tracer. python settings.py  (about a minute)
Coarse grid: one ray at each corner of m-pixel cells; inside a cell the sky direction and g are blended; cells where the blend would
miss by more than tol pixels, or that touch the dark, are traced in full. Screen 3024 x 1890, 100 degrees wide."""
import json, math, os
import numpy as np
import hole as H, fly as F, camera as C
STEP, SETUP, BLEND = 150, 60, 34                              # operations: one ray step, start and end of a ray, blending one pixel
W, Hh = 3024, 1890; OUT = {}
SETS = dict(reference=(1, 40, 0.), default=(8, 20, .25), cheap=(12, 14, 1.))
blk = np.random.default_rng(0)
for a, r in ((0., 6.), (0., 1.), (.9, 6.), (.9, 1.5), (.9, .8)):
    s = H.Path(H.start(60., 1.35, a), a, r).s[-1]; cam = C.Camera(F.aim(40, 0), (0, 0, 1), fov=100, w=W, h=Hh); px = cam.pix
    for name, (m, N, tol) in SETS.items():
        f = lambda x, y, n: H.look(s, cam.rays(x, y)[0] @ F.B.T, a, n)
        if m == 1:
            x, y = blk.uniform(0, W, 60000), blk.uniform(0, Hh, 60000); q, g, k, st = f(x, y, N); t = f(x, y, 160); ok = ~k & ~t[2]; steps = st.mean(); full = 1.; e = np.linalg.norm(q - t[0], axis=1)[ok] / px; ops = SETUP + STEP * steps; ed = float((k != t[2]).mean())
        else:
            X, Y = np.meshgrid(np.arange(0, W + m, m) * 1., np.arange(0, Hh + m, m) * 1.); q, g, k, st = f(X, Y, N); c = lambda z, i, j: z[i:z.shape[0] - 1 + i, j:z.shape[1] - 1 + j]
            # estimate of the blend's error: the bend of the map over neighbouring cells
            b = np.zeros(X.shape)
            for ax in (0, 1): d2 = np.linalg.norm(np.diff(q, 2, axis=ax), axis=-1); b = np.maximum(b, np.pad(d2, [(1, 1), (0, 0)] if ax == 0 else [(0, 0), (1, 1)], mode='edge'))
            bad = np.zeros(c(k, 0, 0).shape, bool); worst = 0; al = np.ones(bad.shape, bool)
            for i in (0, 1):
                for j in (0, 1): bad |= c(b, i, j) / 8 > tol * px * np.maximum(1, 0); al &= c(k, i, j); worst = worst + c(k, i, j)
            bad = (bad | (worst > 0)) & ~al; full = bad.mean()
            i = blk.integers(0, bad.shape[0], 40000); j = blk.integers(0, bad.shape[1], 40000); u, v = blk.random(40000), blk.random(40000); x, y = (j + u) * m, (i + v) * m; t = f(x, y, 160); p = lambda z: ((z[i, j].T * (1 - u) + z[i, j + 1].T * u) * (1 - v) + (z[i + 1, j].T * (1 - u) + z[i + 1, j + 1].T * u) * v).T
            Q = p(q); Q = Q / np.maximum(np.linalg.norm(Q, axis=1), 1e-9)[:, None]; w = f(x, y, N); B_ = bad[i, j]; Q[B_] = w[0][B_]; dk = np.where(B_, w[2], al[i, j]); ok = ~dk & ~t[2]; e = np.linalg.norm(Q - t[0], axis=1)[ok] / px; steps = st.mean(); ops = (SETUP + STEP * steps) / m**2 + full * (SETUP + STEP * w[3][B_].mean()) + BLEND; ed = float((dk != t[2]).mean())
        OUT[f'spin {a:g} r {r:g} {name}'] = dict(cell=m, N=N, steps=float(steps), traced_in_full=float(full), ops_per_pixel=float(ops), sky_error_px_median=float(np.median(e)), sky_error_px_95=float(np.percentile(e, 95)), dark_wrong=ed); print('spin %.1f r %.1f %-9s steps %.0f full %.3f ops/px %.0f err px med %.3f 95%% %.2f dark %.5f' % (a, r, name, steps, full, ops, np.median(e), np.percentile(e, 95), ed), flush=True)
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'settings.json'), 'w'), indent=1)
