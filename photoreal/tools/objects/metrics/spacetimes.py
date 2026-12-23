"""Every space-time behind ONE interface. G = c = 1, lengths in units of the hole's mass M unless stated.

A metric is a record: an integer `kind` and a flat array P. It answers one question, the inverse metric.
Two classes share the integrator in trace.py:

AXIAL (kind < 20). In spherical-Cartesian position x = rho n and momentum p (no pole singularity):
    2H = Ctt E^2 + 2 Ctp E Lz + Cpp Lz^2 + D q^2 + 2 q (S E + T Lz) + G |x cross p|^2
  with E = -p_t, Lz = x p_y - y p_x, q = n.p. Seven smooth functions of (r, z = cos theta), nothing else.
  P[0] = c  radial map r = rho - c/rho. c = 0 is the ordinary radius. c > 0 folds the second sheet of a
            wormhole, or r < 0 inside a ring singularity, into 0 < rho < sqrt(c): one chart, no jump.
  P[1] = s  time slicing. 0 Boyer-Lindquist-like; -1 regular on the future horizon (falling in);
            +1 regular on the past horizon (what a backward camera ray from outside runs into).
CARTESIAN (kind >= 20). H(t, x, p) with all eight derivatives; needed when nothing is symmetric.

Every function takes complex arguments so derivatives are exact by the complex step (Im f(x + i e)/e).
STATUS per family is in FAMILIES: exact solution, approximation, or invented form.
"""
import math
import numpy as np
from numba import njit

PD, REGULAR, SEN, JOHANNSEN, JP, KRZ, QUASIKERR, STATIC, MELVIN, WORMHOLE = range(10)
BAKED = 10
WEAK, KERRSCHILD, VAIDYA, BINARY, MP = 20, 21, 22, 23, 24
JNW, HALO, GRAVASTAR, STAR, TABLE = range(5)
NP = 28


@njit(inline='always', error_model='numpy')
def _sep(s, F, W, dl, a5, y, s2, xi, pt, sig):
    """Carter-separable form: Sig 2H = A5 Dl p_r^2 - (F E - W L)^2/Dl + Pt p_th^2 + (y s2 E - xi L)^2/(Pt s2).
    The null (or advanced) slicing cancels 1/Dl exactly, so horizons are ordinary points."""
    v = 1 / sig; q5 = np.sqrt(a5)
    ctt = y * y * s2 / pt * v; ctp = -y * xi / pt * v; cpp = (xi * xi - pt * pt) / (pt * s2) * v
    if s == 0:
        w = v / dl
        ctt = ctt - F * F * w; ctp = ctp + F * W * w; cpp = cpp - W * W * w
    return ctt, ctp, cpp, a5 * dl * v, s * q5 * F * v, -s * q5 * W * v, pt * v


@njit(inline='always', error_model='numpy')
def _cov(gtt, gtp, gpp, grr, gthth, s2):
    """From covariant components (g_pp and g_tp already divided by s2). Only good outside a horizon."""
    d = gtt * gpp - gtp * gtp * s2  # = det/s2
    o = 0 * d
    return gpp / d, gtp / d, (gtt / d - 1 / gthth) / s2, 1 / grr, o, o, 1 / gthth


@njit(inline='always', error_model='numpy')
def _hermite_table(tab, x, k):
    n = tab.shape[0]; h = tab[1, 0] - tab[0, 0]; i = int(x.real / h)
    i = min(max(i, 0), n - 2); t = (x - tab[i, 0]) / h
    a, b, da, db = tab[i, k], tab[i + 1, k], h * tab[i, k + 2], h * tab[i + 1, k + 2]
    return a + t * (da + t * (3 * (b - a) - 2 * da - db + t * (2 * (a - b) + da + db)))


@njit(error_model='numpy')
def static_ab(P, r, tab):
    """Static round space-times: ds^2 = -A dt^2 + dr^2/B + R^2 dOmega^2. Returns A, B, R^2."""
    sub = int(P[2]); m = P[3]
    if sub == JNW:  # Janis-Newman-Winicour: scalar field, naked singularity at r = 2M/g for g < 1
        g = P[4]; w = 1 - 2 * m / g / r; f = w**g
        return f, f, r * r * w**(1 - g)
    if sub == HALO:  # hole in a Hernquist-like galaxy halo of circular-orbit matter: M_h = P[4], a0 = P[5]
        mh, a0 = P[4], P[5]; xi = 2 * a0 - mh + 4 * m; k = math.sqrt(mh / xi); w = 1 - 2 * m / r
        y = -math.pi * k + 2 * k * np.arctan((r + a0 - mh) / math.sqrt(mh * xi))
        mr = m + mh * r * r / (a0 + r)**2 * w * w
        return w * np.exp(y), 1 - 2 * mr / r, r * r
    if sub == GRAVASTAR:  # de Sitter inside a thin shell at R = P[4], Schwarzschild outside
        R = P[4]; f = 1 - 2 * m / r if r.real > R else 1 - 2 * m * r * r / R**3
        return f, f, r * r
    if sub == STAR:  # constant-density star, light passes through (test object, not a real neutron star)
        R = P[4]
        if r.real > R: return 1 - 2 * m / r, 1 - 2 * m / r, r * r
        b = 1 - 2 * m * r * r / R**3
        return (1.5 * math.sqrt(1 - 2 * m / R) - .5 * np.sqrt(b))**2, b, r * r
    if r.real < P[4]:  # numerical profile (boson star): columns r, ln A, m/r^3, and derivatives
        return np.exp(_hermite_table(tab, r, 1)), 1 - 2 * r * r * _hermite_table(tab, r, 2), r * r
    return 1 - 2 * m / r, 1 - 2 * m / r, r * r


@njit(error_model='numpy')
def wormhole_r(P, l):
    """Areal radius against proper distance l from the throat. P[2] throat, P[3] half-length, P[4] = W/1.42953."""
    b, a, M = P[2], P[3], P[4]
    if M == 0: return np.sqrt(l * l + b * b)  # Ellis
    if abs(l.real) <= a: return b + 0 * l     # 'Dneg' form
    x = 2 * ((l if l.real > 0 else -l) - a) / (math.pi * M)
    return b + M * (x * np.arctan(x) - .5 * np.log(1 + x * x))


@njit(error_model='numpy')
def _baked(P, tab, r, z):
    """Any stationary axisymmetric metric from a small table in (1/r, z^2), bicubic. P: 2 M, 3 a, 4 rows, 5 columns,
    6 largest 1/r. The Kerr zero of Delta is divided out, so the stored numbers are smooth and of order one."""
    m, a, n, k, um = P[2], P[3], int(P[4]), int(P[5]), P[6]; x = 1 / r / um * (n - 1); y = z * z * (k - 1); w = np.zeros(5, np.complex128)
    i = min(max(int(x.real), 0), n - 2); j = min(max(int(y.real), 0), k - 2); s, t = x - i, y - j
    for p in range(4):
        q = s - (p - 1); A = 1 + 0 * s
        for c in range(4):
            if c != p: A = A * (s - (c - 1)) / (p - c)
        for q in range(4):
            B = 1 + 0 * t
            for c in range(4):
                if c != q: B = B * (t - (c - 1)) / (q - c)
            e = ((i + p) * (k + 2) + j + q)  # one ring of padding on every side
            for c in range(5): w[c] += A * B * tab[e, c]
    dl = 1 - 2 * m / r + a * a / (r * r); o = 0 * r
    return w[0] / dl, w[1] / (dl * r**3), w[2] / (dl * r**4), w[3] * dl, o, o, w[4] / (r * r)


def bake(m, n=64, k=16, rmin=None):
    """Table of a Boyer-Lindquist-like metric. Rebuild cost: (n + 2)(k + 2) evaluations of the seven functions."""
    M, a = m.P[2] if m.kind not in (STATIC,) else 1., m.P[3] if m.kind in (JP, KRZ, QUASIKERR, REGULAR, SEN, JOHANNSEN) else (m.P[7] if m.kind == PD else 0.)
    M = -m.P[3] / 2 if m.kind == PD else M; b = m if m.P[1] == 0 else m.with_chart(0.); rmin = rmin or 1.008 * (M + math.sqrt(max(M * M - a * a, 0))); um = 1 / rmin; T = np.zeros(((n + 2) * (k + 2), 5))
    for i in range(-1, n + 1):
        u = um * i / (n - 1)
        for j in range(k + 2):
            z2 = (j - 1) / (k - 1); ue = u if abs(u) > 1e-9 else 1e-5 * um
            # padding outside [0, 1] continues the functions analytically
            z = np.sqrt(complex(z2 if z2 != 1 else 1 - 1e-7)); r = 1 / ue; c = b.coef(r, z).real; dl = 1 - 2 * M / r + a * a / r**2
            T[(i + 1) * (k + 2) + j] = c[0] * dl, c[1] * dl * r**3, c[2] * dl * r**4, c[3] / dl, c[6] * r * r
    o = Metric(m.name + ', baked', BAKED, [M, a, n, k, um], 0., tab=T, status=m.status); return o


@njit(error_model='numpy')
def coef(kind, P, tab, rho, z, sg):
    """The seven functions at (rho, z). sg = +-1 picks the NUT gauge regular on that half of the axis."""
    c = P[0]; s = P[1]; r = rho - c / rho if c != 0 else rho
    s2 = 1 - z * z
    if abs(s2) < 1e-24: s2 = s2 + 1e-24
    if kind == PD:
        # P: 2..6 radial quartic, 7 a, 8 NUT l, 9 a3, 10 a4, 11 xi, 12 alpha a/omega, 13 alpha l/omega
        a, l, xi = P[7], P[8], P[11]
        dl = P[2] + r * (P[3] + r * (P[4] + r * (P[5] + r * P[6]))); pt = 1 - z * (P[9] + z * P[10])
        om = 1 - (P[13] + P[12] * z) * r; w = l + a * z; al = a + sg * l
        o = _sep(s, r * r + al * al, a * xi, dl, 1 + 0 * r, a + 2 * l * sg / (1 + sg * z) if l != 0 else a + 0 * z,
                 s2, xi, pt, (r * r + w * w) / (om * om))
    elif kind == REGULAR:  # Kerr with a running mass. P: 2 M, 3 a, 4 length g, 5: 0 Bardeen 1 Hayward
        m, a, g = P[2], P[3], P[4]
        mr = m * r**3 / (r * r + g * g)**1.5 if P[5] == 0 else m * r**3 / (r**3 + 2 * m * g * g)
        o = _sep(s, r * r + a * a, a, r * r - 2 * mr * r + a * a, 1 + 0 * r, a + 0 * z, s2, 1., 1 + 0 * z, r * r + a * a * z * z)
    elif kind == SEN:  # P: 2 M, 3 a, 4 Q; 2b = Q^2/M
        m, a = P[2], P[3]; b2 = P[4]**2 / m; w = r * r + b2 * r
        o = _sep(s, w + a * a, a, w - 2 * m * r + a * a, 1 + 0 * r, a + 0 * z, s2, 1., 1 + 0 * z, w + a * a * z * z)
    elif kind == JOHANNSEN:  # P: 2 M, 3 a, 4 alpha13, 5 alpha22, 6 alpha52, 7 eps3
        m, a = P[2], P[3]; u = m / r
        o = _sep(s, (r * r + a * a) * (1 + P[4] * u**3), a * (1 + P[5] * u * u), r * r - 2 * m * r + a * a, 1 + P[6] * u * u,
                 a + 0 * z, s2, 1., 1 + 0 * z, r * r + a * a * z * z + P[7] * m * m * u)
    elif kind == JP:  # P: 2 M, 3 a, 4 eps3
        m, a = P[2], P[3]; sig = r * r + a * a * z * z; h = P[4] * m**3 * r / sig**2; dl = r * r - 2 * m * r + a * a
        o = _cov(-(1 - 2 * m * r / sig) * (1 + h), -2 * a * m * r / sig * (1 + h),
                 r * r + a * a + 2 * a * a * m * r * s2 / sig + h * a * a * (sig + 2 * m * r) * s2 / sig,
                 sig * (1 + h) / (dl + a * a * s2 * h), sig, s2)
    elif kind == KRZ:  # P: 2 M, 3 a, 4..8 d1..d5. Reduced form: Kerr exactly when all d = 0
        m, a = P[2], P[3]; r0 = m + math.sqrt(m * m - a * a); u = r0 / r; sg2 = 1 + a * a * z * z / (r * r)
        n2 = 1 - 2 * m / r + a * a / (r * r) + P[4] * (1 - u) * u**3
        w = (2 * m * a / (r * r) + (P[5] + P[6] * z * z) * u**3) / sg2; b = 1 + (P[7] + P[8] * z * z) * u * u
        k2 = 1 + a * a / (r * r) + a * w * s2 / r
        o = _cov(-(n2 - w * w * s2) / k2, -w * r, k2 * r * r, sg2 * b * b / n2, sg2 * r * r, s2)
    elif kind == QUASIKERR:  # P: 2 M, 3 a, 4 eps. Quadrupole Q = -M (a^2 + eps M^2)
        m, a = P[2], P[3]; f = 1 - 2 * m / r; g = P[4] * (1 - 3 * z * z); lg = -np.log(f)
        f1 = -5 * (r - m) / (8 * m * r * (r - 2 * m)) * (2 * m * m + 6 * m * r - 3 * r * r) - 15 * r * (r - 2 * m) / (16 * m * m) * lg
        f2 = 5 / (8 * m * r) * (2 * m * m - 3 * m * r - 3 * r * r) + 15 / (16 * m * m) * (r * r - 2 * m * m) * lg
        o = _sep(0., r * r + a * a, a, r * r - 2 * m * r + a * a, 1 + 0 * r, a + 0 * z, s2, 1., 1 + 0 * z, r * r + a * a * z * z)
        # the perturbation g^{ab} -> g^{ab} - eps h^{ab}, angular parts equal so they join G
        o = (o[0] - g * f1 / f, o[1], o[2], o[3] - g * f1 * f, o[4], o[5], o[6] + g * f2 / (r * r))
    elif kind == STATIC:
        A, B, R2 = static_ab(P, r, tab); q = 0 * A
        o = (q - 1 / A if s == 0 else q, q, q, B, s * np.sqrt(B / A), q, 1 / R2)
    elif kind == MELVIN:  # Schwarzschild in a magnetic universe. P: 2 M, 3 B
        f = 1 - 2 * P[2] / r; k = P[3]**2 * r * r / 4; lam = 1 + k * s2; v = 1 / (lam * lam); q = 0 * f
        # g^pp = L^2/(r^2 s2); minus g^thth/s2 leaves (L^4 - 1)/(L^2 r^2 s2), regular
        cpp = v / (r * r) * k * (2 + k * s2) * (lam * lam + 1)
        o = (-v / f if s == 0 else q, q, cpp, f * v, s * v, q, v / (r * r))
    elif kind == BAKED: o = _baked(P, tab, r, z)
    else:  # WORMHOLE. P: 2 throat, 3 half-length, 4 M_dneg, 5 redshift mass m, 6 J. Rotation as Teo: w = 2J/R^3
        R = wormhole_r(P, r); N = np.exp(-P[5] / R); w = 2 * P[6] / R**3; v = 1 / (N * N)
        o = (-v, w * v, -w * w * v, 1 + 0 * R, 0 * R, 0 * R, 1 / (R * R))
    if c != 0:
        j = 1 / (1 + c / (rho * rho))
        o = (o[0], o[1], o[2], o[3] * j * j, o[4] * j, o[5] * j, o[6])
    return o


# ---- Cartesian class ----------------------------------------------------------------------------

@njit(inline='always', error_model='numpy')
def ks_null(x, y, z, a):
    """Kerr-Schild radius and one-form (ingoing): g = eta + 2 f l l with f = m r^3/(r^4 + a^2 z^2)."""
    b = x * x + y * y + z * z - a * a; r = np.sqrt(.5 * (b + np.sqrt(b * b + 4 * a * a * z * z))); q = r * r + a * a
    return r, (r * x + a * y) / q, (r * y - a * x) / q, z / r


@njit(error_model='numpy')
def binary_orbit(P, t):
    """Circular orbit, or a shrinking one if P[10] > 0 (time to merger, leading-order decay). Returns separation,
    phase, rate. P: 2 m1, 3 m2, 4 chi1, 5 chi2, 6 separation at t = 0, 7 phase, 8 remnant mass, 9 remnant spin."""
    m = P[2] + P[3]; d0 = P[6]
    if P[10] <= 0:
        w = math.sqrt(m / d0**3); return d0 + 0 * t, P[7] + w * t, w + 0 * t
    x = 1 - t / P[10]
    if x.real < 1e-6: x = 1e-6 + 0 * x
    d = d0 * x**.25; w0 = math.sqrt(m / d0**3)
    return d, P[7] + w0 * P[10] * 1.6 * (1 - x**.625), np.sqrt(m / d**3)


@njit(error_model='numpy')
def binary_terms(P, t, x, y, z, l):
    """The superposed holes as g = eta + sum f_k l_k l_k. Fills l (3, 4) and returns the three weights f."""
    d, ph, w = binary_orbit(P, t); m1, m2 = P[2], P[3]; m = m1 + m2; q = 0.
    # below 3 m apart the pair is replaced by its remnant over a smooth step
    if P[10] > 0: q = min(max((4.0 - d.real / m) / 2., 0.), 1.); q = q * q * (3 - 2 * q)
    c, s = np.cos(ph), np.sin(ph); o = 0 * x; F = [o, o, o]
    for k in range(3):
        if k == 2:
            if q <= 0: continue
            mk, ak, wt = P[8], P[9] * P[8], q; X, Y, bx, by = x, y, o, o
        else:
            if q >= 1: continue
            mk = m1 if k == 0 else m2; ak = (P[4] if k == 0 else P[5]) * mk; wt = 1 - q
            R = d * (m2 / m if k == 0 else -m1 / m)
            X, Y, bx, by = x - R * c, y - R * s, -R * w * s, R * w * c
        b2 = bx * bx + by * by; ga = 1 / np.sqrt(1 - b2)
        k2 = (ga - 1) / b2 if b2.real > 1e-14 else .5 + 0 * b2  # Lorentz boost at fixed coordinate time
        bd = bx * X + by * Y; xr, yr = X + k2 * bd * bx, Y + k2 * bd * by
        r, l1, l2, l3 = ks_null(xr, yr, z, ak); r2 = r * r; F[k] = 2 * wt * mk * r2 * r / (r2 * r2 + ak * ak * z * z)
        bl = bx * l1 + by * l2; l[k, 0] = ga * (1 - bl); l[k, 1] = l1 + k2 * bl * bx - ga * bx; l[k, 2] = l2 + k2 * bl * by - ga * by; l[k, 3] = l3
    return F[0], F[1], F[2]


@njit(error_model='numpy')
def binary_rhs(P, y, o):
    """Equations of motion with one real solve: x' = u = g^-1 p and p'_a = (1/2) d_a (sum f (l.u)^2) at fixed u."""
    l = np.zeros((3, 4), np.complex128); F = binary_terms(P, y[0] + 0j, y[1] + 0j, y[2] + 0j, y[3] + 0j, l); g = np.zeros((4, 4)); g[0, 0] = -1.; g[1, 1] = g[2, 2] = g[3, 3] = 1.
    for k in range(3):
        for i in range(4):
            for j in range(4): g[i, j] += F[k].real * l[k, i].real * l[k, j].real
    b = y[4:8].copy()
    for i in range(3, 0, -1):
        for j in range(i):
            q = g[j, i] / g[i, i]
            for k in range(i + 1): g[j, k] -= q * g[i, k]
            b[j] -= q * b[i]
    for i in range(4):
        q = b[i]
        for k in range(i): q -= g[i, k] * o[k]
        o[i] = q / g[i, i]
    for a in range(4):
        c = [y[0] + 0j, y[1] + 0j, y[2] + 0j, y[3] + 0j]; c[a] += 1e-30j; F = binary_terms(P, c[0], c[1], c[2], c[3], l); h = 0.
        for k in range(3): v = l[k, 0] * o[0] + l[k, 1] * o[1] + l[k, 2] * o[2] + l[k, 3] * o[3]; h += (F[k] * v * v).imag
        o[4 + a] = .5 * h / 1e-30


@njit(error_model='numpy')
def gcart(kind, P, t, x, y, z):
    """Covariant metric of the superposed pair."""
    g = np.zeros((4, 4), np.complex128); g[0, 0] = -1.; g[1, 1] = g[2, 2] = g[3, 3] = 1.; l = np.zeros((3, 4), np.complex128); F = binary_terms(P, t, x, y, z, l)
    for k in range(3):
        for i in range(4):
            for j in range(4): g[i, j] += F[k] * l[k, i] * l[k, j]
    return g


@njit(error_model='numpy')
def h2cart(kind, P, t, x, y, z, e, px, py, pz):
    """2H for the Cartesian class; e is p_t."""
    p2 = px * px + py * py + pz * pz
    if kind == KERRSCHILD:  # P: 2 M, 3 a, 4 slicing sign (+1 ingoing), 5 sheet
        a = P[3]; r, l1, l2, l3 = ks_null(x, y, z, a * P[4]); f = P[2] * r**3 / (r**4 + a * a * z * z)
        k = -e * P[4] + l1 * px + l2 * py + l3 * pz
        return p2 - e * e - 2 * f * k * k
    if kind == VAIDYA:  # P: 2 m0, 3 m1, 4 t0, 5 width, 6 sign: +1 infalling (v = t + r), -1 outgoing radiation
        r = np.sqrt(x * x + y * y + z * z); v = t + P[6] * r; w = (v - P[4]) / P[5]
        f = 1. + 0 * w if w.real > 18 else 0 * w if w.real < -18 else 1 / (1 + np.exp(-2 * w)); m = P[2] + (P[3] - P[2]) * f; k = -e * P[6] + (x * px + y * py + z * pz) / r
        return p2 - e * e - 2 * m / r * k * k
    if kind == WEAK or kind == MP:  # P: 2 count, then (x, y, z, m) each
        U = 0 * x
        for i in range(int(P[2])):
            j = 3 + 4 * i; U += P[j + 3] / np.sqrt((x - P[j])**2 + (y - P[j + 1])**2 + (z - P[j + 2])**2)
        if kind == MP: w = (1 + U)**2; return p2 / w - e * e * w  # exact: extremal charged holes at rest
        w = 1 + U / 2; return p2 / w**4 - (e * w / (1 - U / 2))**2  # exact for one mass; pairs to O(U^2)
    g = gcart(kind, P, t, x, y, z); v = np.empty(4, np.complex128); v[0] = e; v[1] = px; v[2] = py; v[3] = pz
    b = v.copy()  # solve g u = p by elimination, spatial block first (always well conditioned)
    for i in range(3, 0, -1):
        for j in range(i):
            q = g[j, i] / g[i, i]
            for k in range(i + 1): g[j, k] -= q * g[i, k]
            b[j] -= q * b[i]
    h = 0j
    u = np.empty(4, np.complex128)
    for i in range(4):
        q = b[i]
        for k in range(i): q -= g[i, k] * u[k]
        u[i] = q / g[i, i]; h += v[i] * u[i]
    return h


# ---- records --------------------------------------------------------------------------------------

class Metric:
    """kind, P, and what the tracer and the interface need to know."""

    def __init__(self, name, kind, p, chart=1., cmap=0., tab=None, status='', horizon=None, flat=True, label=None):
        self.name, self.kind = name, kind; self.P = np.zeros(NP); self.P[0] = cmap
        self.P[1] = chart; self.P[2:2 + len(p)] = p
        if kind >= 20: self.P[:] = 0; self.P[2:2 + len(p)] = p
        self.tab = np.zeros((2, 5)) if tab is None else np.ascontiguousarray(tab, float)
        self.status, self.flat, self.label = status, flat, label or name; self._h = horizon

    def with_chart(self, s):
        import copy
        m = copy.copy(self); m.P = self.P.copy(); m.P[1] = s; return m

    def with_sheet(self, c):
        import copy
        m = copy.copy(self); m.P = self.P.copy(); m.P[0] = c; return m

    @property
    def bl_only(self): return self.kind in (JP, KRZ, QUASIKERR, WORMHOLE)

    def coef(self, rho, z=0., sg=1):
        r = complex(rho); r = r if r.imag else r + 1e-60j  # keeps 1/Delta finite exactly on a horizon
        try: return np.array(coef(self.kind, self.P, self.tab, r, complex(z), float(sg)))
        except ZeroDivisionError: return np.array(coef(self.kind, self.P, self.tab, r * (1 + 1e-9), complex(z), float(sg)))  # a double root

    def cov(self, r, z=0., s=0.):
        """Covariant g_tt, g_tphi, g_phiphi, g_rr, g_thth at r (complex allowed), Boyer-Lindquist-like slicing."""
        m = self if self.P[1] == s else self.with_chart(s); C = m.coef(r, z)
        s2 = 1 - z * z; tt, tp, pp = C[0], -C[1], C[2] + C[6] / s2; d = tt * pp - tp * tp
        return np.array([pp / d, -tp / d, tt / d, 1 / C[3], 1 / C[6]])

    def horizons(self, lo=1e-3, hi=1e4):
        """All sign changes of g^rr (the radial function), largest first."""
        if self.kind >= 20 or self.kind == WORMHOLE: return []
        f = lambda r: self.coef(r)[3].real if self.kind != QUASIKERR else r * r - 2 * self.P[2] * r + self.P[3]**2
        if self.kind == PD: q = lambda r: np.polyval(self.P[2:7][::-1], r)
        else: q = f
        lo = max(lo, {JNW: 2 * self.P[3] / max(self.P[4], 1e-9) * 1.0001}.get(int(self.P[2]), lo)) if self.kind == STATIC else lo
        x = np.geomspace(lo, hi, 6000); y = np.array([q(v) for v in x]); out = []
        for i in np.nonzero(y[1:] * y[:-1] < 0)[0]:
            a, b, ya = x[i], x[i + 1], y[i]
            for _ in range(60):
                c = (a + b) / 2; yc = q(c)
                if yc * ya > 0: a = c
                else: b = c
            out.append((a + b) / 2)
        return out[::-1]


def pd_record(M=1., a=0., Q=0., l=0., Lam=0., acc=0., name=None, chart=1., cmap=0., G=0., **k):
    """Plebanski-Demianski family in Griffiths-Podolsky variables -> nine numbers the ray code needs."""
    if acc and l and not a: raise ValueError('accelerating pure NUT is outside this family')
    e2 = Q * Q + G * G; w = a if (acc and not l) else ((a * a + l * l) / a if acc else 1.)
    aw, lw = (acc, 0.) if (acc and not l) else (acc * a / w, acc * l / w)  # alpha a/omega, alpha l/omega
    A = acc / w if a else 0.; d = a * a - l * l
    kap = (1 + 2 * lw * M - 3 * lw * lw * e2 - l * l * Lam) / (1 + 3 * lw * lw * d)  # omega^2 k/(a^2 - l^2)
    X = d * kap + e2; Y = A * A * X + Lam / 3
    if acc and not a: X = e2; Y = Lam / 3
    eps = kap + 4 * lw * M - (a * a + 3 * l * l) * Y
    if acc and not a: eps = 1 - acc * acc * e2  # limit a -> 0 of the line above
    n = l * kap - (A * d) * M + d * l * Y if a else l * kap + d * l * Y
    # radial: X - 2 M r + eps r^2 - 2 alpha n/omega r^3 - (alpha^2 k + Lam/3) r^4
    c3 = -2 * A * n if a else 2 * acc * acc * M
    c4 = -(A * A * kap * d + Lam / 3) if a else -(acc * acc + Lam / 3)
    a3 = 2 * aw * M - 4 * aw * lw * X - 4 * Lam / 3 * a * l; a4 = -aw * aw * X - Lam / 3 * a * a
    xi = 1 - a3 - a4  # azimuth made smooth on the north axis; any leftover string lies on the south one
    return Metric(name or 'Plebanski-Demianski', PD, [X, -2 * M, eps, c3, c4, a, l, a3, a4, xi, aw, lw], chart, cmap,
                  status='exact', flat=not (Lam or acc), **k)


def minkowski(): return pd_record(0., name='Minkowski')
def schwarzschild(): return pd_record(1., name='Schwarzschild')
def kerr(a, **k): return pd_record(1., a, name='Kerr', **k)
def bardeen(g, a=0.): return Metric('Bardeen', REGULAR, [1., a, g, 0], status='invented (regular)')
def hayward(g, a=0.): return Metric('Hayward', REGULAR, [1., a, g, 1], status='invented (regular)')
def kerr_sen(a, Q): return Metric('Kerr-Sen', SEN, [1., a, Q], status='exact (string theory)')
def johannsen(a, a13=0., a22=0., a52=0., e3=0.): return Metric('Johannsen', JOHANNSEN, [1., a, a13, a22, a52, e3], status='invented (test form)')
def johannsen_psaltis(a, e3): return Metric('Johannsen-Psaltis', JP, [1., a, e3], 0., status='invented (test form)')
def krz(a, *d): return Metric('KRZ (reduced)', KRZ, [1., a, *d], 0., status='invented (test form)')
def quasi_kerr(a, eps): return Metric('Quasi-Kerr (Hartle-Thorne quadrupole)', QUASIKERR, [1., a, eps], 0., status='approximate, first order in the quadrupole')
def jnw(g): return Metric('Janis-Newman-Winicour', STATIC, [JNW, 1., g], status='exact (scalar field)')
def halo_hole(mh, a0): return Metric('Hole in a galaxy halo', STATIC, [HALO, 1., mh, a0], status='exact (orbiting matter)')
def gravastar(R): return Metric('Gravastar', STATIC, [GRAVASTAR, 1., R], 0., status='invented (thin shell)')
def constant_star(R): return Metric('Constant-density star', STATIC, [STAR, 1., R], 0., status='exact (toy matter)')
def melvin(B, M=1.): return Metric('Schwarzschild-Melvin', MELVIN, [M, B], status='exact', flat=False)
def wormhole(b=1., m=0., J=0., half=0., W=0.):
    return Metric('Wormhole', WORMHOLE, [b, half, W / 1.42953, m, J], 0., cmap=(b / 2)**2 if not (half or W) else (b / 2 + half / 2 + .01)**2,
                  status='exact line element, unphysical matter')
def weak(masses): return Metric('Point masses', WEAK, [len(masses), *np.ravel(masses)], status='exact for one, first order for more')
def majumdar_papapetrou(masses): return Metric('Majumdar-Papapetrou', MP, [len(masses), *np.ravel(masses)], status='exact')
def kerr_schild(a, sign=-1.): return Metric('Kerr (Kerr-Schild)', KERRSCHILD, [1., a, sign], status='exact')
def vaidya(m0, m1, t0, w, sign=1.): return Metric('Vaidya', VAIDYA, [m0, m1, t0, w, sign], status='exact (null dust)')
def binary(m1=.5, m2=.5, chi1=0., chi2=0., d=10., phase=0., mf=.95, af=.69, tmerge=0.):
    return Metric('Binary (superposed)', BINARY, [m1, m2, chi1, chi2, d, phase, mf, af, tmerge], status='approximate')


def boson_star(phi0=.1, n=4001):
    """Mini boson star (free complex scalar), solved by shooting on the field frequency. Units G = c = mass of
    the field quantum = 1, then rescaled so the star's mass is 1. Returns (Metric, info). EXACT up to ODE error."""
    @njit
    def rhs(r, y, w2):  # y = lnA (up to a constant), m/r^3-like mass, phi, psi = phi'
        lnA, m, f, g = y; B = 1 - 2 * m / r if r > 0 else 1.; A = math.exp(lnA)
        rho = .5 * ((w2 / A + 1) * f * f + B * g * g); pr = .5 * ((w2 / A - 1) * f * f + B * g * g)
        dm = 4 * math.pi * r * r * rho; dA = 2 * (m + 4 * math.pi * r**3 * pr) / (r * r * B); db = -2 * dm / r + 2 * m / (r * r)
        dg = -(2 / r + .5 * dA + .5 * db / B) * g + (1 - w2 / A) / B * f
        return np.array([dA, dm, g, dg])

    @njit
    def shoot(w2, f0, h, N, out):
        y = np.array([0., 0., f0, 0.]); r = 1e-6; y[1] = 4 * math.pi / 3 * r**3 * .5 * (w2 + 1) * f0 * f0
        for i in range(N):
            if out.shape[0] > 1: out[i, 0] = r; out[i, 1:] = y
            a = rhs(r, y, w2); b = rhs(r + h / 2, y + h / 2 * a, w2); c = rhs(r + h / 2, y + h / 2 * b, w2); d = rhs(r + h, y + h * c, w2)
            y = y + h / 6 * (a + 2 * b + 2 * c + d); r += h
            if y[2] < 0: return -1, i
            if y[2] > f0 * 1.001 or y[3] > 0: return 1, i
        return 0, N
    h = .01; N = 6000; no = np.zeros((1, 5)); lo, hi = 1.0, 1.0
    while shoot(hi, phi0, h, N, no)[0] > 0: hi *= 1.05
    lo = hi / 1.05
    for _ in range(200):
        c = (lo + hi) / 2
        if c == lo or c == hi: break
        if shoot(c, phi0, h, N, no)[0] < 0: hi = c
        else: lo = c
    o = np.zeros((N, 5)); _, k = shoot(lo, phi0, h, N, o); k = int(k * .9); i = max(20, int(np.argmin(np.abs(o[:k, 3])))); o = o[:i]
    m = o[-1, 2]; r1 = o[-1, 0]; shift = math.log(1 - 2 * m / r1) - o[-1, 1]; w = math.sqrt(lo) * math.exp(shift / 2)
    R = o[:, 0] / m; la = o[:, 1] + shift; mr = o[:, 2] / m / R**3; mr[0] = mr[1]
    g = np.linspace(0, R[-1], n); la, mr = np.interp(g, R, la), np.interp(g, R, mr)
    # smooth derivatives: from the ODE for lnA; central differences for m/r^3
    dl = np.gradient(la, g, edge_order=2); dm = np.gradient(mr, g, edge_order=2)
    q = np.searchsorted(o[:, 2], .99 * m); info = dict(mass=m, freq=w, r99=o[q, 0] / m, max2m_r=float(np.max(2 * o[1:, 2] / o[1:, 0])))
    return Metric('Boson star', STATIC, [TABLE, 1., g[-1] * .999], 0., tab=np.stack([g, la, mr, dl, dm], 1), status='exact (numerical)'), info
