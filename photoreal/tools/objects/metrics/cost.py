"""Work per ray, per metric. python cost.py ops | steps | f32
ops    counts real operations of one evaluation of the seven functions WITH both derivatives, by running the same
       source on a counting dual number (needs no GPU; run with NUMBA_DISABLE_JIT=1).
steps  evaluations the general tracer needs so that 99% of rays land within a stated error on the screen.
f32    a fixed-rule Runge-Kutta 4 of the general form in 32-bit against 64-bit, and the fast form beside it."""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, 'results')


class C:
    """Counts a value with two derivatives: product 3 mul + 2 (mul + mul + add), and so on."""
    n = 0; f = 0
    def __init__(s, v): s.v = complex(v)
    real = property(lambda s: s.v.real); imag = property(lambda s: s.v.imag)
    def _b(s, o, fn, both, one):
        k = isinstance(o, C); C.n += both if k else one; return C(fn(s.v, o.v if k else o))
    def __add__(s, o): return s._b(o, lambda a, b: a + b, 3, 1)
    __radd__ = __add__
    def __sub__(s, o): return s._b(o, lambda a, b: a - b, 3, 1)
    def __rsub__(s, o): return s._b(o, lambda a, b: b - a, 3, 1)
    def __mul__(s, o): return s._b(o, lambda a, b: a * b, 7, 3)
    __rmul__ = __mul__
    def __truediv__(s, o): return s._b(o, lambda a, b: a / b, 8, 3)
    def __rtruediv__(s, o): return s._b(o, lambda a, b: b / a if a != 0 else 0, 8, 4)
    def __neg__(s): return C(-s.v)
    def __pow__(s, p):
        if p in (2, 3, 4): C.n += {2: 4, 3: 6, 4: 6}[p]
        else: C.f += 1; C.n += 4
        return C(s.v**p)
    def __abs__(s): return abs(s.v)
    def _f(s, fn): C.f += 1; C.n += 4; return C(fn(s.v))
    def sqrt(s): return s._f(np.sqrt)
    def exp(s): return s._f(np.exp)
    def log(s): return s._f(np.log)
    def arctan(s): return s._f(np.arctan)


def ops():
    import spacetimes as S, sheets as Z
    out = {}
    extra = {'quasikerr': S.quasi_kerr(.3, .3), 'kndsnut': S.pd_record(1, .5, .3, l=.2, Lam=1e-3), 'dneg': S.wormhole(1., half=.5, W=.05)}
    for n, m in {**{k: v[0] for k, v in Z.CASES.items() if v[0] is not None}, **extra}.items():
        C.n = C.f = 0; S.coef(m.kind, m.P, m.tab, C(7.3), C(.31), 1.); out[n] = dict(ops=C.n, functions=C.f)
    return out


REMAINDER = 118  # operations of trace.rhs beyond the seven functions, counted by hand from its source


def pixel_error(m, Y, R, Q, w, px):
    """Direction error divided by how fast the direction changes across a pixel; also the plain angle."""
    ok = (R.status == Q.status) & (Q.status == 0); D = Q.dir.reshape(-1, w, 3); g = np.linalg.norm(np.gradient(D, axis=1), axis=2) + np.linalg.norm(np.gradient(D, axis=0), axis=2)
    e = np.linalg.norm(R.dir - Q.dir, axis=1) / np.maximum(g.ravel(), 1e-12) * px; return e[ok], ((R.status == 0) != (Q.status == 0)).mean()


def steps(names=None):
    import spacetimes as S, trace as T, sheets as Z
    out = {}; w, h = 90, 54; half = 12.; mpx = 2 * half / w  # 1 sample = mpx r_g; a 600 px shadow has 0.0173 r_g pixels
    for n in names or Z.CASES:
        m = Z.metric(n); d = T.image_dirs(w, h, half, 50.).reshape(-1, 3); Y = T.launch(m, T.place(m, 50., math.radians(80.)), d); Q = T.trace(m, Y, 1e-11, steps=3000); row = []
        for tol in (1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 1e-6, 1e-7):
            R = T.trace(m, Y, tol, steps=3000); e, bad = pixel_error(m, Y, R, Q, w, mpx); row.append((tol, float(R.steps.mean()), float(np.percentile(R.steps, 99)), float(R.evals.mean()), float(np.median(e)), float(np.quantile(e, .99)), float(bad)))
        out[n] = row; print(n, [(f'{a:.0e}', round(b), round(v), f'{q:.1e}') for a, b, _, v, _, q, _ in row], flush=True)
    return out


def general_rk4(m, Y, eta, dt, max_steps=6000, sky=1e4):
    """Kerr-Newman in the regular slicing, vectorised, in float type dt. The seven functions by complex step."""
    ct = np.complex64 if dt is np.float32 else np.complex128; a, M, X = (dt(v) for v in (m.P[7], -m.P[3] / 2, m.P[2])); eps = dt(1e-15)

    def f(x, p, E):
        r = np.sqrt((x * x).sum(1)); n = x / r[:, None]; z = n[:, 2]; A = []
        for rc, zc in ((r + ct(1j * eps), z.astype(ct)), (r.astype(ct), z + ct(1j * eps))):
            s2 = 1 - zc * zc; v = 1 / (rc * rc + a * a * zc * zc); dl = rc * rc - 2 * M * rc + X; F = (rc * rc + a * a) * v; A.append((a * a * s2 * v, -a * v, dl * v, F, -a * v, v))
        q = (n * p).sum(1); L = x[:, 0] * p[:, 1] - x[:, 1] * p[:, 0]; pp = (p * p).sum(1); xp = q * r; LL = r * r * pp - xp * xp
        w = (E * E, 2 * E * L, q * q, 2 * q * E, 2 * q * L, LL); hr = sum(c.imag * k for c, k in zip(A[0], w)) / (2 * eps); hz = sum(c.imag * k for c, k in zip(A[1], w)) / (2 * eps)
        ctt, ctp, D, s, t, G = (c.real for c in A[0]); u = D * q + s * E + t * L; b = ctp * E + q * t; k = u / r; zx = np.stack([-x[:, 1], x[:, 0], 0 * z], 1); zp = np.stack([p[:, 1], -p[:, 0], 0 * z], 1); e = np.array([0, 0, 1], dt)
        dx = u[:, None] * n + G[:, None] * ((r * r)[:, None] * p - xp[:, None] * x) + b[:, None] * zx
        dp = -(hr[:, None] * n + (hz / r)[:, None] * (e - z[:, None] * n) + k[:, None] * (p - q[:, None] * n) + b[:, None] * zp + G[:, None] * (pp[:, None] * x - xp[:, None] * p))
        return dx, dp, r
    x, p, E = Y[:, 1:4].astype(dt), Y[:, 5:8].astype(dt), -Y[:, 4].astype(dt); st = np.full(len(x), 4); out = np.zeros((len(x), 3)); ns = np.zeros(len(x), int); i = np.arange(len(x)); rh = dt(m.horizons()[0] * .98)
    for _ in range(max_steps):
        X_, P_, e_ = x[i], p[i], E[i]; a1, b1, r = f(X_, P_, e_); v = np.sqrt((a1 * a1).sum(1)); h = (dt(eta) * r / v / np.sqrt(1 + 6 / r))[:, None]
        a2, b2, _ = f(X_ + h / 2 * a1, P_ + h / 2 * b1, e_); a3, b3, _ = f(X_ + h / 2 * a2, P_ + h / 2 * b2, e_); a4, b4, _ = f(X_ + h * a3, P_ + h * b3, e_)
        dxx = a1 + 2 * a2 + 2 * a3 + a4; x[i] = X_ + h / 6 * dxx; p[i] = P_ + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4); ns[i] += 1; r = np.sqrt((x[i] * x[i]).sum(1))
        c = r < rh; esc = (r > sky) & ((x[i] * dxx).sum(1) > 0); st[i[c]] = 1; st[i[esc]] = 0; out[i[esc]] = a4[esc]; i = i[~(c | esc)]
        if not i.size: break
    return st, out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-30), ns


def f32():
    import spacetimes as S, trace as T, fast as F
    from types import SimpleNamespace as N_; res = {}; w, h, half = 90, 54, 12.; mpx = 2 * half / w
    for n, m in (('kerr9', S.kerr(.9)), ('kn', S.pd_record(1, .6, .6))):
        d = T.image_dirs(w, h, half, 50.).reshape(-1, 3); Y = T.launch(m, T.place(m, 50., math.radians(80.)), d); Q = T.trace(m, Y, 1e-11); rows = []
        for eta in (.3, .2, .1, .05, .025):
            for dt in (np.float64, np.float32):
                s, D, ns = general_rk4(m, Y, eta, dt); e, bad = pixel_error(m, Y, N_(status=s, dir=D), Q, w, mpx); rows.append(('general RK4', eta, dt.__name__, float(ns.mean()), float(np.median(e)), float(np.quantile(e, .99)), float(bad))); print(n, rows[-1], flush=True)
        for K in (6, 10, 15, 20, 40):
            for dt in (np.float64, np.float32):
                f = F.Rays(m, Y, K, dt).run(); s = np.where(f.done, 0, 1); e, bad = pixel_error(m, Y, N_(status=s, dir=f.dir), Q, w, mpx); rows.append(('fast', K, dt.__name__, float(f.steps.mean()), float(np.median(e)), float(np.quantile(e, .99)), float(bad))); print(n, rows[-1], flush=True)
        res[n] = rows
    return res


def baked(names=None):
    """How small a table of the seven functions may be. Errors in r_g on the screen, against the exact functions."""
    import spacetimes as S, trace as T
    M = dict(jp=(S.johannsen_psaltis(.6, 2.), 1.83), krz=(S.krz(.6, .6, 0, 0, .3, 0), 1.83), qk=(S.quasi_kerr(.3, .3), 2.25), halo=(S.halo_hole(10, 100), None), kerr=(S.kerr(.9), None)); out = {}; w, h = 60, 36
    d = T.image_dirs(w, h, 12, 50.).reshape(-1, 3)
    for n in names or M:
        m, rm = M[n]; m = m.with_chart(0.); Y = T.launch(m, T.place(m, 50., math.radians(80)), d); Q = T.trace(m, Y, 1e-9, steps=3000); out[n] = []
        for nk in ((16, 6), (32, 8), (64, 12), (128, 16)):
            R = T.trace(S.bake(m, *nk, rmin=rm), Y, 1e-7, steps=3000); e, bad = pixel_error(m, Y, R, Q, w, 24 / w); out[n].append((*nk, float(np.median(e)), float(np.quantile(e, .99)), float(bad), float(R.steps.mean()))); print(n, out[n][-1], flush=True)
    return out


def props():
    """Radii, shadow width on the equator for a distant viewer, and disc efficiency, for the document's table."""
    import spacetimes as S, orbits as O, sheets as Z
    out = {}; r5 = lambda v: None if v is None else round(float(v), 4)
    for n in [*Z.CASES, 'qk']:
        m = Z.metric(n) if n != 'qk' else S.quasi_kerr(.3, .3); L, R = O.light_rings(m), O.light_rings(m, -1); sh = (O.critical_impact(m, L[0], 1) - O.critical_impact(m, R[0], -1)) if L and R and n != 'ellis' else None
        i, j = O.isco(m), O.isco(m, -1); E = O.circular(m, i)[2] if i else np.nan
        out[n] = dict(horizons=[r5(v) for v in m.horizons()], light=[r5(v) for v in L], retro=[r5(v) for v in R], isco=r5(i), isco_retro=r5(j), ergo=r5(O.ergosphere(m)), shadow=r5(sh), eff=r5(1 - E) if i else None); print(n, out[n], flush=True)
    return out


if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True); w = sys.argv[1]; r = globals()[w](*([sys.argv[2:]] if len(sys.argv) > 2 else [])); json.dump(r, open(f'{RES}/{w}{"-" + sys.argv[2] if len(sys.argv) > 2 else ""}.json', 'w'), indent=0)
    if w == 'ops': print(r)
