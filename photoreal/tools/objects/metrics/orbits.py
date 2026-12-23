"""What a thin disc and the interface need from any stationary axisymmetric metric: horizons, light rings, innermost
stable orbit, ergosphere, circular and plunging gas, and the no-torque disc of Page and Thorne generalised to any
metric. Everything comes from the covariant (t, phi) block on the equator, with exact derivatives."""
import numpy as np
import spacetimes as S

EPS = 1e-30


def block(m, r):
    """g_tt, g_tphi, g_phiphi and their r-derivatives on the equator, plus g_rr. r in the metric's own radius."""
    c = m.P[0]; rho = (r + np.sqrt(r * r + 4 * c)) / 2 if c else r  # the static slicing keeps (t, phi) scalars
    j = 1 + c / rho**2 if c else 1.
    g = m.cov(rho + 1j * EPS); d = g.imag / EPS / j
    return g.real, d


def omega(m, r, sign=1):
    g, d = block(m, r); q = d[1]**2 - d[0] * d[2]
    return (-d[1] + sign * np.sqrt(q)) / d[2] if q >= 0 else np.nan


def circular(m, r, sign=1):
    """Omega, u^t, energy, angular momentum of a circular geodesic; nan where none exists."""
    g, d = block(m, r); q = d[1]**2 - d[0] * d[2]
    if not q >= 0 or d[2] == 0: return (np.nan,) * 4
    w = (-d[1] + sign * np.sqrt(q)) / d[2]; n = -(g[0] + 2 * g[1] * w + g[2] * w * w)
    if n <= 0: return w, np.nan, np.nan, np.nan
    ut = n**-.5; return w, ut, -(g[0] + g[1] * w) * ut, (g[1] + g[2] * w) * ut


def _roots(f, x):
    y = np.array([f(v) for v in x]); out = []
    for i in np.nonzero(np.isfinite(y[1:]) & np.isfinite(y[:-1]) & (y[1:] * y[:-1] < 0))[0]:
        a, b, s = x[i], x[i + 1], np.sign(y[i])
        for _ in range(48):
            c = (a + b) / 2
            if f(c) * s > 0: a = c
            else: b = c
        out.append((a + b) / 2)
    return out


def outside(m, hi=60., n=700):
    h = [r for r in m.horizons() if r < hi]
    if m.kind == S.PD and m.P[6] < 0 and h:  # keep below the cosmological or acceleration horizon
        hs = m.horizons(); hi = min(hi, hs[0] * .999); h = hs[1:]
    lo = h[0] * (1 + 1e-6) if h else {S.JNW: 2 / max(m.P[4], 1e-9) * (1 + 1e-6)}.get(int(m.P[2]), .02) if m.kind == S.STATIC else .02
    return lo + (hi - lo) * (np.linspace(0, 1, n) + 3.7e-10)**3  # the offset avoids landing exactly on a double root


def light_rings(m, sign=1, **k):
    """Equatorial circular light orbits: g_tt + 2 g_tp W + g_pp W^2 = 0 at the geodesic W."""
    def f(r):
        g, d = block(m, r); b = (-g[1] + sign * np.sqrt(max(g[1]**2 - g[0] * g[2], 0))) / g[2]  # light speed round the ring
        return d[0] + 2 * d[1] * b + d[2] * b * b
    return _roots(f, outside(m, **k))[::-1]


def critical_impact(m, r, sign=1):
    """L/E of light on the ring at r: the shadow half-width on the equator for a distant viewer at 90 degrees."""
    g, _ = block(m, r); return 1 / ((-g[1] + sign * np.sqrt(g[1]**2 - g[0] * g[2])) / g[2])


def vertical(m, r, sign=1, h=1e-3):
    """Squared vertical frequency sign: + means stable against tilting. Second difference in z on the potential."""
    w, ut, E, L = circular(m, r, sign); f = lambda z: (lambda q: q[2] * E * E + 2 * q[1] * E * L + q[0] * L * L)(m.cov(r, z)) / 1
    def V(z):
        q = m.cov(r, z).real; D = q[1]**2 - q[0] * q[2]
        return (q[2] * E * E + 2 * q[1] * E * L + q[0] * L * L) / D
    return -(V(h) - V(0.)) / h**2


def isco(m, sign=1, **k):
    """Outermost radius where circular orbits stop being stable to in-out motion (dE/dr = 0). None if all are stable."""
    f = lambda r, e=1e-5: (circular(m, r * (1 + e), sign)[2] - circular(m, r * (1 - e), sign)[2])
    x = outside(m, **k); r = [v for v in _roots(f, x) if f(v * (1 + 1e-3)) > 0]  # unstable inside, stable outside
    return max(r) if r else None


def inner_edge(m, sign=1, **k):
    """Where the thin disc stops: the innermost stable orbit, or the smallest radius with a bound circular orbit."""
    r = isco(m, sign, **k)
    if r: return r
    x = [v for v in outside(m, **k) if np.isfinite(circular(m, v, sign)[2])]
    return max(min(x) if x else .05, .05)


def outer_edge(m, rin, hi):
    """Outermost stable orbit: finite when expansion or acceleration pulls gas away (dE/dr turns negative again)."""
    r = np.linspace(rin * 1.05, hi, 400); E = np.array([circular(m, v)[2] for v in r]); k = np.nonzero(~(np.diff(E) > 0))[0]; return r[k[0]] if k.size else hi


def ergosphere(m, z=0.):
    """Largest radius with g_tt = 0 at this cos(theta), or None."""
    r = _roots(lambda v: m.cov(v, z)[0].real, outside(m)); return max(r) if r else None


def plunge(m, r, E, L):
    """u^r and covariant u_r (in the metric's own slicing) of gas falling with fixed E, L on the equator."""
    C = m.coef(r).real; a, b, c = C[3], 2 * (C[4] * E + C[5] * L), C[0] * E * E + 2 * C[1] * E * L + (C[2] + C[6]) * L * L + 1
    q = np.sqrt(max(b * b - 4 * a * c, 0)); k = (-b - q) / (2 * a) if m.P[1] > 0 or m.P[1] == 0 else 2 * c / (-b + q) if (-b + q) else np.nan
    return a * k + b / 2, k


def disc_table(m, rout=30., n=600, sign=1, rin=None):
    """r, Omega, u^t, and flux shape F(r) of the steady no-torque disc:
       F ~ -Omega' / (sqrt(-g3) (E - Omega L)^2) * int (E - Omega L) L' dr   (units Mdot/4 pi)."""
    rin = rin or inner_edge(m, sign, hi=max(60, 2 * rout)); r = rin * 1.0001 + (rout - rin) * np.linspace(0, 1, n)**2
    C = np.array([circular(m, v, sign) for v in r]); w, ut, E, L = C.T; y = E - w * L
    det = np.array([(lambda g: np.sqrt(np.abs((g[1]**2 - g[0] * g[2]) * g[3])))(block(m, v)[0]) for v in r])
    dw, dL = np.gradient(w, r, edge_order=2), np.gradient(L, r, edge_order=2); f = y * dL
    I = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(r))])
    F = -dw / det / y**2 * I; F[~np.isfinite(F)] = 0
    return r, w, ut, np.maximum(F, 0), E, L


def summary(m, sign=1, **k):
    return dict(horizons=m.horizons(), light=light_rings(m, sign, **k), light_retro=light_rings(m, -1, **k), isco=isco(m, sign, **k),
                isco_retro=isco(m, -1, **k), ergo=ergosphere(m))
