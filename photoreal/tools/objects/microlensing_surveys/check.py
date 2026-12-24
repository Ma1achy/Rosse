"""Magnification against an independent code: VBMicrolensing (V. Bozza, LGPL-3.0), used here only as a test tool; nothing copied from it.
python3 check.py [part of parts]: random single, binary and planetary events with a uniform or limb-darkened star."""
import base, sys, numpy as np
import multi, single


def cases(n, kind, seed=4):
    g = np.random.default_rng([seed, len(kind)])
    for _ in range(n):
        rho = 10**g.uniform(-3.3, -1); gam = g.choice([0., .4]); q = 10**(g.uniform(-1.3, 0) if kind == 'binary' else g.uniform(-5.5, -2.5)); s = 10**g.uniform(-.5, .5)
        if kind == 'single': yield 0., 0., g.uniform(0, 3 if g.random() < .5 else 3 * rho) + 0j, rho, gam; continue
        z, e = multi.binary(s, q); X, Y = multi.critical(z, e, 720)
        # half near a caustic, where codes differ most, half anywhere within 1.5 rings
        if g.random() < .5: p = Y.ravel()[g.integers(Y.size)] + rho * 2 * np.sqrt(g.random()) * np.exp(2j * np.pi * g.random())
        else: p = 1.5 * np.sqrt(g.random()) * np.exp(2j * np.pi * g.random())
        yield s, q, complex(p), rho, gam


def compare(kind, n, part=0, parts=1):
    """Relative differences ours / theirs - 1, for every parts-th case."""
    import VBMicrolensing; v = VBMicrolensing.VBMicrolensing(); v.Tol = 1e-4; v.RelTol = 1e-4; out = []
    for i, (s, q, p, rho, gam) in enumerate(cases(n, kind)):
        if i % parts != part: continue
        v.a1 = 3 * gam / (2 + gam)                          # their linear law 1 - a (1 - mu); ours is written with Gamma
        if kind == 'single': a = float(single.disc_limb(abs(p), rho, gam)); b = _single(v, abs(p), rho, gam)
        else:
            z, e = multi.binary(s, q); a = float(multi.light(np.array([p]), rho, [gam], z, e, cells=24)[0, 0])
            b = v.BinaryMag2(s, q, p.real, p.imag, rho) if gam == 0 else v.BinaryMagDark(s, q, p.real, p.imag, rho, 1e-4)
        out.append((a / b - 1, s, q, p.real, p.imag, rho, gam, a, b))
    return np.array(out)


def _single(v, u, rho, gam):
    """Their finite-source disc for one lens comes from a table on disk; use the binary routine with a vanishing companion instead."""
    return v.BinaryMag2(.01, 1e-9, u, 0., rho) if gam == 0 else v.BinaryMagDark(.01, 1e-9, u, 0., rho, 1e-4)


if __name__ == '__main__':
    part, parts = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 1)
    for kind in ('single', 'binary', 'planet'): r = compare(kind, 400, part, parts); np.save(f'{base.HERE}/out/check_{kind}_{part}.npy', r); d = np.abs(r[:, 0]); print(kind, len(r), 'median %.1e  95%% %.1e  worst %.1e' % (np.median(d), np.quantile(d, .95), d.max()), 'worst case', np.round(r[d.argmax()], 6))
