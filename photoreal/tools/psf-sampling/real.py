"""real.py place|march <view> <spread,...>: the versions on the renderer's own march. Two questions kept apart:
  place: every ray returns the true light of its line (so only where rays fall and how they are shared is tested)
  march: every ray is the renderer's own march at a step length and dust filter; cost is counted in march steps
Truth: a ray every half pixel, half-pixel dust filter, a sixteenth of the step, under the true spread and the pixel's box."""
import sys, json, os, time, numpy as np, psf as M, scene as S
M.BLUE = None
def field(view, kind): a = S.dense(view, kind)[..., 1:4].astype(float); return M.Dense(a, 2, S.MAR)
def spreads(name): a = np.fromfile(f'{S.D}/kernels/{name}.f32', 'f4').reshape(3, -1); n = int(a.shape[1] ** .5); return M.unit(a.reshape(3, n, n).astype(float))
PLACE = [(8, 1), (4, 1), (2, 1), (1, 1), (4, 16), (2, 16), (1, 16)]
MARCH = [('march', 2, 1), ('quarter', 4, 1), ('blurred', 2, 1), ('march', 2, 16), ('quarter', 4, 16), ('blurred', 2, 16), ('blurquarter', 4, 16)]
def score(I, T): c = slice(12, -12); I, T = I[c, c], T[c, c]; m = T.mean((0, 1)); g = I.mean((0, 1)) / m; e = lambda A: float(np.sqrt((((A - T) / m) ** 2).mean())); return dict(rms=e(I), shape=e(I / g), bright=float(g.mean()))
def run(view, names, what='place'):
    f = f'{S.D}/real-{view}-{what}.json'; out = json.load(open(f)) if os.path.exists(f) else {}; tr = field(view, 'true')
    for n in names:
        P = spreads(n); T = tr.truth(P); print(view, n, what, 'pixels under the spread', M.neff(M.with_pixel(P)).round(1), flush=True)
        jobs = [(None, s, fr) for s, fr in PLACE] if what == 'place' else MARCH
        for v in 'ABCEFH':
            row = []
            for kind, s, fr in jobs:
                k = f'{n} {v} {kind} {s} {fr}'
                if k not in out: out[k] = score(M.VERSIONS[v](tr if kind is None else field(view, kind), P, tr.h, tr.w, s, fr), T); json.dump(out, open(f, 'w'), indent=0)
                row.append(out[k])
            print('  ', v, ' '.join(f"{100 * q['rms']:6.1f}" + ('' if what == 'place' else f"({100 * q['bright'] - 100:+.0f}%)") for q in row), flush=True)
if __name__ == '__main__': run(sys.argv[2], sys.argv[3].split(','), sys.argv[1])
