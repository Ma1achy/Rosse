"""Electron density seen through, nuclei, and the exact states of hydrogen. Projected density of a round atom is a function of one distance, so an atom costs one table read a pixel."""
import json, math, os
import numpy as np
from matter import EL, IX, u01
HERE = os.path.dirname(os.path.abspath(__file__)); _t = None
def tables():
    """For each element: sum of its density along a line, by the line's distance from the middle (angstrom). Electrons per square angstrom."""
    global _t
    if _t is None:
        J = json.load(open(HERE + '/atoms.json')); r = np.array(J['r']); q = np.exp(np.linspace(math.log(3e-5), math.log(5.5), 220)); _t = {'q': np.log(q)}; z = np.concatenate([[0], np.exp(np.linspace(math.log(1e-6), math.log(6.), 700))])
        for e in EL: n = np.array(J[e]['n']); f = np.log(np.maximum(n, 1e-30)); R = np.sqrt(q[:, None] ** 2 + z[None] ** 2); v = np.exp(np.interp(np.log(np.maximum(R, r[0])), np.log(r), f, right=-80)); _t[e] = 2 * np.sum((v[:, 1:] + v[:, :-1]) / 2 * np.diff(z), 1)
    return _t
def line(e, d): t = tables(); return np.exp(np.interp(np.log(np.maximum(d, 3e-5)), t['q'], np.log(np.maximum(t[e], 1e-30)), right=-80))
def project(E, P, field, W, H, eye=0., fade=0., only=None, reach=3.2, weight=None):
    """Sum over atoms. eye > 0: seen from that height over z = 0 (angstrom), nearer atoms larger. fade: light lost by depth, 1/angstrom. weight: electrons -> scattering, by element."""
    out = np.zeros((H, W)); px = field / W
    for e, p in zip(E, P):
        el = EL[e]
        if only and el not in only: continue
        s = eye / (eye - p[2]) if eye else 1.
        if s <= 0: continue
        cx, cy = W / 2 + p[0] * s / px, H / 2 - p[1] * s / px; R = min(reach * s / px, 6000) + 1; x0, x1, y0, y1 = max(0, int(cx - R)), min(W, int(cx + R) + 2), max(0, int(cy - R)), min(H, int(cy + R) + 2)
        if x0 >= x1 or y0 >= y1: continue
        X = (np.arange(x0, x1) + .5 - cx) * px / s; Y = (np.arange(y0, y1) + .5 - cy) * px / s; d = np.sqrt(X[None] ** 2 + Y[:, None] ** 2); w = (weight(el) if weight else 1.) * (math.exp(fade * min(p[2], 0)) if fade else 1); out[y0:y1, x0:x1] += w * line(el, d)
    return out
def blur(a, s):
    """Gauss blur of s pixels, by Fourier."""
    if s <= .05: return a
    h, w = a.shape; p = int(min(3 * s + 2, 200)); b = np.pad(a, p, mode='reflect' if p < min(h, w) else 'edge'); fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]; return np.fft.irfft2(np.fft.rfft2(b) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), b.shape)[p:p + h, p:p + w]
def counts(a, per, seed):
    """Counting noise: a is a mean signal around 1, per the counts a pixel at 1."""
    g = np.random.Generator(np.random.PCG64(seed)); return g.poisson(np.maximum(a, 0) * per) / per
# ---- nuclei: charge in e per cubic fermi. c, a, w of the three-parameter Fermi shape (PRIOR, tables of electron scattering), charge radius in fermi
NUC = {'O': (8, 2.608, .513, -.051, 2.699), 'Si': (14, 3.340, .580, -.233, 3.122), 'Mg': (12, 3.108, .607, -.163, 3.057), 'Na': (11, 2.90, .57, 0, 2.994), 'C': (6, 2.355, .5224, -.149, 2.470)}
def nuclear(e, r):
    if e == 'H': k = math.sqrt(12) / .8409; return k ** 3 / (8 * math.pi) * np.exp(-k * r)      # the dipole form: an exponential with the measured charge radius
    Z, c, a, w, _ = NUC[e]; f = lambda r: np.maximum((1 + w * r * r / (c * c)) / (1 + np.exp(np.clip((r - c) / a, -60, 60))), 0); q = np.linspace(0, 14, 4001); n = np.sum(4 * math.pi * q * q * f(q)) * (q[1] - q[0]); return Z * f(r) / n
def nucleus(e, field, W, H):
    """Charge along the line of sight, field in fermi."""
    x = (np.arange(W) + .5 - W / 2) * field / W; y = (H / 2 - np.arange(H) - .5) * field / W; d = np.sqrt(x[None] ** 2 + y[:, None] ** 2); q = np.linspace(0, max(d.max(), 1) + .1, 500); z = np.linspace(0, 14, 1500); t = 2 * np.sum(nuclear(e, np.sqrt(q[:, None] ** 2 + z[None] ** 2)), 1) * (z[1] - z[0]); return np.interp(d, q, t)
# ---- hydrogen, exactly
def orbital(n, l, m, x, y, z):
    """Real state of hydrogen; x y z in bohr. m > 0: cos, m < 0: sin."""
    r = np.sqrt(x * x + y * y + z * z) + 1e-12; rho = 2 * r / n; k = n - l - 1; L0, L1 = np.ones_like(r), 1 + 2 * l + 1 - rho
    if k == 0: L = L0
    else:
        a, b = L0, L1
        for i in range(1, k): a, b = b, ((2 * i + 1 + 2 * l + 1 - rho) * b - (i + 2 * l + 1) * a) / (i + 1)
        L = b
    N = math.sqrt((2 / n) ** 3 * math.factorial(n - l - 1) / (2 * n * math.factorial(n + l))); ct = z / r; q = abs(m); st = np.sqrt(np.maximum(1 - ct * ct, 0)); pm = np.ones_like(r)
    for i in range(q): pm = pm * (2 * i + 1) * st
    pl = pm; pn = ct * (2 * q + 1) * pm
    if l == q: Pl = pl
    else:
        a, b = pl, pn
        for i in range(q + 1, l): a, b = b, ((2 * i + 1) * ct * b - (i + q) * a) / (i - q + 1)
        Pl = b
    Y = math.sqrt((2 * l + 1) / (4 * math.pi) * math.factorial(l - q) / math.factorial(l + q)); ph = np.arctan2(y, x)
    if m: Y = Y * math.sqrt(2) * (np.cos(q * ph) if m > 0 else np.sin(q * ph))
    return N * np.exp(-rho / 2) * rho ** l * L * Pl * Y
class H2plus:
    """One electron shared by two protons, solved exactly: in the coordinates mu, nu of the two distances the equation falls apart into two lines. Total energy -.6026342 hartree at R = 2 bohr."""
    def __init__(s, R=2., g=1):
        s.R = R; N = 60; j = np.arange(N) * 2 + (0 if g else 1)
        def A_of(p2):
            # nu part in Legendre functions: -((1-nu^2)Y')' + p2 (1 - nu^2) Y = -A Y with p2 = -R^2 E / 2 > 0
            M = np.zeros((N, N)); a = lambda l: (l + 1) / math.sqrt((2 * l + 1) * (2 * l + 3))
            for i, l in enumerate(j):
                M[i, i] = l * (l + 1) + p2 * (1 - a(l) ** 2 - (a(l - 1) ** 2 if l else 0))
                if i + 1 < N: M[i, i + 1] = M[i + 1, i] = -p2 * a(l) * a(l + 1)
            w, v = np.linalg.eigh(M); return w[0], v[:, 0]
        n = 700; hh = 1. / n
        def en(p2):
            # mu part on mu = 1 + t^2/(1-t)*2: smallest eigenvalue must match A. finite volumes
            L = 1 + 26 / math.sqrt(p2); xf = 1 + (L - 1) * (np.arange(n + 1) * hh) ** 2; xc = (xf[1:] + xf[:-1]) / 2; w = np.diff(xf); k = (xf ** 2 - 1); d = np.diff(xc); T = np.zeros((n, n)); i = np.arange(n - 1); c = k[1:-1] / d; T[i, i] += c; T[i + 1, i + 1] += c; T[i, i + 1] -= c; T[i + 1, i] -= c; T += np.diag((p2 * (xc ** 2 - 1) - 2 * R * xc) * w); q = np.sqrt(w); S = T / q[:, None] / q[None]; e, v = np.linalg.eigh(S); return e[0], xc, v[:, 0] / q
        lo, hi = .3, 6.
        for _ in range(26):
            p2 = (lo + hi) / 2; A, cv = A_of(p2); e, xc, X = en(p2)
            # separation: mu part eigenvalue e = -A' ; root of e + A
            if e + A > 0: hi = p2
            else: lo = p2
        s.Eel = -2 * p2 / R ** 2; s.E = s.Eel + 1 / R; s.xc, s.X, s.j, s.cv = xc, X * np.sign(X[0]), j, cv
        nu = np.linspace(-1, 1, 801); Y = s.Y(nu); s.N = 1.; V = R ** 3 / 8 * 2 * math.pi * np.sum(np.array([(s.X ** 2 * (xc ** 2 - n0 ** 2) * np.gradient(xc)).sum() for n0 in nu]) * Y ** 2) * (nu[1] - nu[0]); s.N = 1 / math.sqrt(V)
    def Y(s, nu):
        out = np.zeros_like(nu); a, b = np.ones_like(nu), nu; P = [a, b]
        for l in range(1, int(s.j[-1]) + 1): P.append(((2 * l + 1) * nu * P[-1] - l * P[-2]) / (l + 1))
        for l, c in zip(s.j, s.cv): out = out + c * math.sqrt(l + .5) * P[l]
        return out * (1 if s.cv[0] > 0 else -1)
    def __call__(s, x, y, z):
        a = np.sqrt(x * x + y * y + (z - s.R / 2) ** 2); b = np.sqrt(x * x + y * y + (z + s.R / 2) ** 2); mu, nu = (a + b) / s.R, np.clip((b - a) / s.R, -1, 1); nn = np.linspace(-1, 1, 801); return s.N * np.interp(mu, s.xc, s.X, right=0) * np.interp(nu, nn, s.Y(nn))
