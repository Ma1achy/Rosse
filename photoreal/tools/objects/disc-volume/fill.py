"""One full ray for every 4 or 8 pixels, the rest filled in along the streaks. python fill.py OUT view[,view] [width]
round: Gaussian mean of the nearby full rays, in linear light, so none is lost. streaks: the same with the Gaussian stretched along the local streak and squeezed
across it. The direction comes from the sparse rays themselves (structure tensor of the round fill), so no guide has to be marched. A guide march through the
baked grid was tried and brought nothing: its fine detail is wrong (kept as 'guide alone' for the record).
Error as in cost.py: rms of ln(brightness) after a 3x3 mean on lit gas, against every pixel marched with the same rays at full quality.
Reads: a full sample 12, a leap 1; the round fill 9 to 25 pixels, the streak fill 50 to 80 with its tensor. Rays are kept in OUT/fill-VIEW.npz."""
import json, os, sys
import numpy as np
from numba import njit, prange
from scipy.ndimage import uniform_filter, gaussian_filter
import link, shots as S, model as M, march as X, develop as V

FULL = dict(step=.4, dtau=.45, stop=6., leap=True)


def mask(h, w, n, k=0):
    """One pixel in n, spread evenly (n = 2, 4, 8); k picks another set of pixels for the next frame."""
    y, x = np.mgrid[0:h, 0:w]
    if n == 1: return np.ones((h, w), bool)
    if n == 2: return (x + y + k) % 2 == 0
    if n == 4: return (x + 2 * (y % 2) + k) % 4 == 0
    return (x + 3 * y + k) % 8 == 0


@njit(parallel=True, cache=True)
def gather(L, m, T, rad):
    """Weighted mean of the pixels of L where m. T: [y, x] -> a, b, c of the quadratic form a dx^2 + 2 b dx dy + c dy^2."""
    h, w = m.shape; o = np.empty_like(L)
    for y in prange(h):
        for x in range(w):
            if m[y, x]: o[y, x] = L[y, x]; continue
            s = 0.0; a = np.zeros(3); A, B, C = T[y, x]
            for v in range(max(y - rad, 0), min(y + rad + 1, h)):
                for u in range(max(x - rad, 0), min(x + rad + 1, w)):
                    if not m[v, u]: continue
                    i, j = u - x, v - y; e = np.exp(-.5 * (A * i * i + 2 * B * i * j + C * j * j)) + 1e-6 / (i * i + j * j); s += e
                    for c in range(3): a[c] += e * L[v, u, c]
            for c in range(3): o[y, x, c] = a[c] / s
    return o


def round_fill(L, m, n): k = 1 / {2: .7, 4: .9, 8: 1.25}[n]**2; return gather(L, m, np.broadcast_to(np.array([k, 0., k]), m.shape + (3,)).copy(), {2: 2, 4: 3, 8: 4}[n])


def streak_fill(L, m, n, eps):
    """Along the streak the spread is up to 2.2 times wider and across it as much narrower, by how strongly the tensor points one way."""
    l = np.log(round_fill(L, m, n) @ V.LUMA + eps); gy, gx = np.gradient(gaussian_filter(l, {2: .5, 4: .8, 8: 1.2}[n])); q = {2: 1.5, 4: 2., 8: 3.}[n]; xx, xy, yy = (gaussian_filter(k, q) for k in (gx * gx, gx * gy, gy * gy))
    d = np.sqrt((xx - yy)**2 + 4 * xy**2); one = np.clip(d / (xx + yy + 1e-9), 0, 1); th = .5 * np.arctan2(2 * xy, xx - yy); c, s = np.cos(th), np.sin(th)       # (c, s): across the streak
    sd = {2: .7, 4: .9, 8: 1.25}[n]; a = 1 + 1.2 * one; ka = (a / sd)**2; kl = 1 / (a * sd)**2; return gather(L, m, np.stack([ka * c * c + kl * s * s, (ka - kl) * c * s, ka * s * s + kl * c * c], -1), {2: 3, 4: 4, 8: 6}[n])


def main(out, views, w=640):
    w = int(w); h = w * 9 // 16; sc = None; rows = []
    for view in views.split(','):
        f = f'{out}/fill-{view}.npz'
        if not os.path.exists(f):
            sc = sc or X.Scene(M.Disc(**S.HERO), nr=160, npn=768, nq=64); v = dict(S.VIEWS[view]); eye = X.orbit_eye(v.pop('dist'), v.pop('inc')); sh = lambda **k: (lambda q: (q[0], q[4].sum(0) / (w * h)))(sc.shoot(eye, w=w, h=h, **{**FULL, **v, **k})[1])
            a, na = sh(); b, nb = sh(step=.7, dtau=.6, skin=.2, stop=4.); g, ng = sh(baked=True, step=1.2, dtau=.8, skin=.4, stop=3.); np.savez(f, ref=a, full=b, g=g, n=np.array([na, nb, ng]))
        z = np.load(f); ref, full, g, (nf, nc, ng) = z['ref'], z['full'].astype(float), z['g'], z['n']; y = ref @ V.LUMA; top = np.percentile(y, 99); lit = y > 1e-2 * top; eps = 1e-3 * top; T = lambda i: np.log(uniform_filter(i @ V.LUMA, 3) + eps); R = T(ref); e = V.meter(ref, 3. if view != 'near' else 2.2); P = [V.develop(ref, exposure=e)[0], V.develop(z['full'], exposure=e)[0]]
        cf = 12 * nc[0] + nc[2]; print(view, 'samples, knots, leaps a ray: reference', nf.round(), 'full', nc.round(), 'guide', ng.round(), flush=True)
        def note(name, im, reads): d = (T(im) - R)[lit]; rows.append(dict(view=view, name=name, rms=round(float(d.std()), 3), mean=round(float(np.log(im[lit].mean() / ref[lit].mean())), 3), reads=round(float(reads)))); print(rows[-1], flush=True)
        note('every pixel, coarser steps', full, cf); note('guide alone', g, 3 * ng[0] + ng[2])
        for n in (2, 4, 8):
            for name, F, c in (('round', round_fill(full, mask(h, w, n), n), 12), ('streaks', streak_fill(full, mask(h, w, n), n, eps), 65)): note(f'1 in {n}, {name}', F, cf / n + c); P.append(V.develop(F.astype(np.float32), exposure=e)[0])
        S.grid(out, 'fill-' + view, P, 2)
    json.dump(rows, open(f'{out}/fill.json', 'w'), indent=1)


if __name__ == '__main__': main(*sys.argv[1:])
