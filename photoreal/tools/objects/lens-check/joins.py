"""Where separate methods meet. Every number is in pixels of a 3024-pixel, 60 degree picture.
  python3 joins.py steps | f32 | grid
"""
import json, math, sys
import numpy as np
import ours as O, skies as S, truth as T
import speed as V                                    # the code under test in 32-bit batches

PX = S.PIX


def err(r, th, a, psi, az, opt=None, rs=600.0):
    """Vector error (ours - exact) of the far direction for view angles psi from the hole's centre."""
    n = np.array([math.sin(th), 0, math.cos(th)]); F = S.basis(-n)
    d = np.cos(psi)[:, None] * F[0] + np.sin(psi)[:, None] * (np.cos(az)[:, None] * F[1] + np.sin(az)[:, None] * F[2])
    st, D, _ = T.sky(r, th, d, a); so, E, _ = O.hole_sky(r, th, d, a, opt, rs); return np.where((st + so == 0)[:, None], E - D, np.nan) / PX


def steps():
    R = {}
    for a, th in ((0., 1.5), (.9, 1.2), (.998, 1.5)):
        # 1. the camera crosses the sphere of 600: same directions just outside and just inside
        r0 = O.r_of(600.0, a); az = np.tile(np.linspace(0, 6.28, 40), 200); psi = np.repeat(np.geomspace(5.6 / 600, 3.0, 200), 40)
        j = err(r0 * (1 + 1e-7), th, a, psi, az) - err(r0 * (1 - 1e-7), th, a, psi, az); j = np.linalg.norm(j, axis=1); R['camera crosses 600, spin %g' % a] = [float(np.nanmedian(j)), float(np.nanmax(j[psi > .02]))]
        # 2. closest approach 150: a ring on the screen where the integrator takes over from one bend
        for rho in (700., 2000., 1e4, 1e5, 1e6):
            r = O.r_of(rho, a); az = np.linspace(0, 6.28, 200); q = math.asin(150 / rho); e = [err(r, th, a, np.full(200, q * (1 + s)), az) for s in (-3e-9, 3e-9)]; j = np.linalg.norm(e[1] - e[0], axis=1); R['bend/integrate ring at %g, spin %g' % (rho, a)] = [float(np.nanmedian(j)), float(np.nanmax(j))]
        # slope: change of error per pixel either side of the ring, at 1e4
        r = O.r_of(1e4, a); q = math.asin(150 / 1e4); s = np.array([-4, -2, 2, 4]) * PX; e = np.array([err(r, th, a, np.full(50, q + x), np.linspace(0, 6.28, 50)) for x in s]); R['slope change at the ring (px per px), spin %g' % a] = [float(np.nanmax(np.linalg.norm((e[3] - e[2]) - (e[1] - e[0]), axis=1) / 2))] * 2
        # 3. whole error along an approach
        for rho in (1e6, 1e5, 1e4, 3e3, 1e3, 601, 599, 300, 100, 30, 12):
            r = O.r_of(rho, a); lo = 5.4 / rho * 1.35 if rho > 20 else .9; psi = np.repeat(np.geomspace(max(lo, 2 * PX), 1.0, 120), 40); q = np.linalg.norm(err(r, th, a, psi, np.tile(np.linspace(0, 6.28, 40), 120)), axis=1); R['approach, camera at %g, spin %g' % (rho, a)] = [float(np.nanmedian(q)), float(np.nanpercentile(q, 99))]
    # 4. an orbit at 1000: error seen in a fixed direction relative to the hole, step to step
    e = np.array([err(1000., t, .9, np.linspace(.02, .5, 60), np.full(60, 1.)) for t in np.linspace(.3, 2.8, 400)]); R['orbit at 1000, largest change per 0.36 deg'] = [0., float(np.nanmax(np.linalg.norm(np.diff(e, axis=0), axis=-1)))]
    for k, v in R.items(): print('%-52s median %.4f  worst %.4f' % (k, *v))
    json.dump(R, open('results/joins.json', 'w'), indent=1)


def f32():
    """The two recommended integrators in 32-bit, start to infinity, against the exact map. Screen error."""
    import holes as H
    R = []
    for a, th in ((0., 1.5), (.9, 1.2), (.998, 1.5)):
        for r0 in (1000., 100., 30., 10., 6., 3.01):
            rng = np.random.default_rng(2); n = 5000; nn = np.array([math.sin(th), 0, math.cos(th)]); F = S.basis(-nn)
            m = 25 / r0; s = rng.uniform(-m, m, (n, 2)) if r0 > 20 else rng.normal(size=(n, 2)) * 1.0; d = F[0] + s[:, :1] * F[1] + s[:, 1:] * F[2]
            if r0 < 4: d = rng.normal(size=(n, 3))
            d /= np.linalg.norm(d, axis=1)[:, None]; st, D, _ = T.sky(r0, th, d, a); g = H.stretch(r0, th, d, D, a); X = np.repeat(r0 * nn[None], n, 0)
            for name, me, par in (('RK4 N=10', 'rkn', 10), ('Taylor 1e-6', 'tay', 1e-6), ('Taylor 1e-7', 'tay', 1e-7)):
                for bits, dt in ((64, np.float64), (32, np.float32)):
                    E, so, ns = V.run(X, d, -a, dt, me, par); k = (st == 0) & (so == 0); q = S.angle(D, E)[k] / np.maximum(g[k], 1e-9) / PX
                    R.append(dict(spin=a, r=r0, method=name, bits=bits, median=float(np.median(q)), p99=float(np.percentile(q, 99)), worst=float(q.max()), fate=int((st != so).sum()), steps=float(ns.mean())))
                    print('spin %.3f r %-6g %-12s %d-bit  median %.4f 99%% %.4f worst %.4f  wrong fate %d of %d  steps %.1f' % (a, r0, name, bits, *[R[-1][x] for x in ('median', 'p99', 'worst', 'fate')], n, R[-1]['steps']), flush=True)
    json.dump(R, open('results/f32.json', 'w'), indent=1)


def cr(t): return np.stack([.5 * t * (-1 + t * (2 - t)), .5 * (2 + t * t * (-5 + 3 * t)), .5 * t * (1 + t * (4 - 3 * t)), .5 * t * t * (t - 1)], 1)


def grid():
    """Rays traced at every 8th pixel only and filled in by a cubic, at the real pixel size: patches of 1024 pixels
    crossing the shadow edge and the first ring. A cell is accepted by the published rule (linear and cubic agree
    to half a footprint, no captured corner). The fill is checked on the screen: error over local stretch."""
    import holes as H
    R = []; k = 8; n = 129; m = (n - 3) * k
    for a, r0 in ((0., 100.), (.9, 30.), (.9, 1000.), (.998, 10.)):
        th = 1.4; nn = np.array([math.sin(th), 0, math.cos(th)]); F = S.basis(-nn); c = T.shadow_static(r0) * 1.0
        for bits in (64, 32):
            ax = math.tan(c) - 300 * PX; x = ax + np.arange(-k, (n - 1) * k) * PX; y = (np.arange(-k, (n - 1) * k) - 200) * PX
            V_ = F[0] + x[None, :, None] * F[1] + y[:, None, None] * F[2]; V_ = V_ / np.linalg.norm(V_, axis=-1, keepdims=True)
            G = V_[::k, ::k]; q = G.shape[:2]
            if bits == 64: so, E, _ = O.hole_sky(r0, th, G, a); so = so.astype(float)
            else: E, so, _ = V.run(np.repeat(r0 * nn[None], q[0] * q[1], 0), G.reshape(-1, 3), -a, np.float32, 'rkn', 10); E = E.reshape(*q, 3).astype(np.float32); so = so.reshape(q).astype(float)
            N = q[0] - 3; j = np.arange(N * k) // k; t = ((np.arange(N * k) % k) / k); w = cr(t).astype(E.dtype)
            row = sum(w[:, p, None, None] * E[j + p] for p in range(4)); cub = sum(w[None, :, p, None] * row[:, j + p] for p in range(4))
            t = t.astype(E.dtype); l = (1 - t)[:, None, None] * E[j + 1] + t[:, None, None] * E[j + 2]; lin = (1 - t)[None, :, None] * l[:, j + 1] + t[None, :, None] * l[:, j + 2]
            cub /= np.linalg.norm(cub, axis=-1, keepdims=True); W = V_[k:k + N * k, k:k + N * k]; st, D, _ = T.sky(r0, th, W, a)
            gx = np.linalg.norm(np.gradient(D, axis=1), axis=-1); gy = np.linalg.norm(np.gradient(D, axis=0), axis=-1); foot = np.maximum(np.maximum(gx, gy), .05 * PX)
            cell = lambda z: np.repeat(np.repeat(z.reshape(N, k, N, k).max((1, 3)), k, 0), k, 1)
            # the engine estimates the footprint from the grid itself
            fx = np.linalg.norm(E[1:-2, 2:-1] - E[1:-2, 1:-2], axis=-1) / k; fy = np.linalg.norm(E[2:-1, 1:-2] - E[1:-2, 1:-2], axis=-1) / k; fg = np.repeat(np.repeat(np.maximum(np.maximum(fx, fy), .05 * PX), k, 0), k, 1)
            edge = sum(so[p:p + N, s:s + N] for p in range(4) for s in range(4)); edge = np.repeat(np.repeat(edge, k, 0), k, 1)
            bad = cell(np.linalg.norm(cub - lin, axis=-1) / fg > .5) | ((edge > 0) & (edge < 16)); ok = ~bad & (edge == 0) & (st == 0); e = S.angle(cub.astype(float), D) / foot
            big = H.stretch(r0, th, W[ok][None], D[ok][None], a)[0]; e = (S.angle(cub.astype(float), D)[ok]) / np.maximum(big, 1e-9) / PX
            lost = int((~bad & (edge == 0) & (st != 0)).sum()) + int((~bad & (edge == 16) & (st == 0)).sum())
            R.append(dict(spin=a, r=r0, bits=bits, traced=float(1 / 64 + bad.mean()), median=float(np.median(e)), p99=float(np.percentile(e, 99)), worst=float(e.max()), missed_fate=lost)); print(R[-1], flush=True)
    json.dump(R, open('results/grid.json', 'w'), indent=1)


if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:]]
