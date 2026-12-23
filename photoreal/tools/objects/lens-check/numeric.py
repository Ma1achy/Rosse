"""Second, slower reference for space-times without a closed form, and a check on truth.py by another road.
Hamilton's equations for light, H = g^{ab} p_a p_b / 2, in Cartesian-like coordinates, exact derivatives by the
complex step, adaptive Dormand-Prince 5(4). Formulas from the literature, own code:

  KN      Kerr-Newman, Kerr-Schild form (Kerr & Schild 1965; Debney, Kerr & Schild 1969)
  PAIR    two holes as a sum of boosted Kerr-Schild terms on a circular orbit, or held still
          (superposed initial data of Matzner, Huq & Shoemaker 1998; approximate, dynamic)
  WEYL    two uncharged holes held apart by a strut: exact static vacuum solution (Bach & Weyl 1922;
          Israel & Khan 1964). Weyl canonical coordinates, holes are rods on the z axis
  MEDIUM  conformally flat n = (1+S)^3/(1-S), S = sum m/2r. This is exactly the time-symmetric Brill-Lindquist
          (puncture) slice with its maximal-slicing lapse, frozen in time

The photon is followed back in time: state (t, x, p) with p its true momentum, step negative.
"""
import math
import numpy as np
from numba import njit, prange

KN, PAIR, WEYL, MEDIUM = range(4)
OUT, IN, LOST = 0, 1, 2


@njit(cache=True, error_model='numpy')
def _ks(X, Y, Z, a):
    b = X * X + Y * Y + Z * Z - a * a; r = np.sqrt(.5 * (b + np.sqrt(b * b + 4 * a * a * Z * Z))); q = r * r + a * a
    return r, (r * X + a * Y) / q, (r * Y - a * X) / q, Z / r


@njit(cache=True, error_model='numpy')
def _weyl(P, x, y, z):
    """U and e^{2k} for rods [z1 -+ m1], [z2 -+ m2]."""
    r2 = x * x + y * y; m1, z1, m2, z2 = P[0], P[1], P[2], P[3]
    if z1 > z2: m1, z1, m2, z2 = m2, z2, m1, z1
    A = (z1 - m1, z1 + m1, z2 - m2, z2 + m2); d0, d1, d2, d3 = z - A[0], z - A[1], z - A[2], z - A[3]
    R0, R1, R2, R3 = np.sqrt(r2 + d0 * d0), np.sqrt(r2 + d1 * d1), np.sqrt(r2 + d2 * d2), np.sqrt(r2 + d3 * d3)
    # R + R' - 2m written so that it stays exact next to a rod: (r^2 + (R+d)(R'-d')) form
    f = (R0 + R1 - 2 * m1) / (R0 + R1 + 2 * m1); g = (R2 + R3 - 2 * m2) / (R2 + R3 + 2 * m2)
    y10, y32 = R0 * R1 + d0 * d1 + r2, R2 * R3 + d2 * d3 + r2
    k = y10 * y32 / (4 * R0 * R1 * R2 * R3) * (R3 * R0 + d3 * d0 + r2) * (R2 * R1 + d2 * d1 + r2) / ((R3 * R1 + d3 * d1 + r2) * (R2 * R0 + d2 * d0 + r2))
    return f * g, k                                   # e^{2U} and e^{2k}


@njit(cache=True, error_model='numpy')
def _pair(P, t, x, y, z, l):
    """P: m1, m2, chi1, chi2, separation, phase at t = 0, orbital rate (0 = held still),
    1 to leave hole 1 out (for tests). Fills l, returns weights."""
    m1, m2, d = P[0], P[1], P[4]; ph = P[5] + P[6] * t; c, s = np.cos(ph), np.sin(ph); F0 = F1 = 0 * x
    for k in range(2):
        mk = P[k]; ak = P[2 + k] * mk; R = d * (m2 if k == 0 else -m1) / (m1 + m2)
        X, Y = x - R * c, y - R * s; v = R * P[6]; g = 1 / math.sqrt(1 - v * v)
        # along the motion e = (-s, c): position in the hole's rest frame at fixed coordinate time
        q = -X * s + Y * c; Xr, Yr = X - (g - 1) * q * s, Y + (g - 1) * q * c
        r, a, b, c3 = _ks(Xr, Yr, z, ak); f = 2 * mk * r ** 3 / (r ** 4 + ak * ak * z * z)
        # boost the covector (1, a, b, c3) back
        w = -a * s + b * c; l[k, 0] = g * (1 - v * w); w2 = g * (w - v)
        l[k, 1] = a - (w2 - w) * s; l[k, 2] = b + (w2 - w) * c; l[k, 3] = c3
        if k == 0: F0 = f * (1 - P[7])
        else: F1 = f
    return F0, F1


@njit(cache=True, error_model='numpy')
def H2(kind, P, t, x, y, z, e, p, q, w):
    """g^{ab} p_a p_b."""
    if kind == KN:
        a, Q = P[1], P[2]; r, a1, a2, a3 = _ks(x, y, z, a); f = (2 * P[0] * r - Q * Q) * r * r / (r ** 4 + a * a * z * z)
        k = -e + a1 * p + a2 * q + a3 * w; return p * p + q * q + w * w - e * e - f * k * k
    if kind == PAIR:
        l = np.zeros((2, 4), np.complex128); f, g = _pair(P, t, x, y, z, l)
        # inverse of eta + f l l + g m m, both null (Woodbury, 2 x 2)
        A = -l[0, 0] * e + l[0, 1] * p + l[0, 2] * q + l[0, 3] * w; B = -l[1, 0] * e + l[1, 1] * p + l[1, 2] * q + l[1, 3] * w
        c = -l[0, 0] * l[1, 0] + l[0, 1] * l[1, 1] + l[0, 2] * l[1, 2] + l[0, 3] * l[1, 3]
        return p * p + q * q + w * w - e * e - (f * A * A + g * B * B - 2 * f * g * c * A * B) / (1 - f * g * c * c)
    if kind == WEYL:
        u, k = _weyl(P, x, y, z); r2 = x * x + y * y; a = x * p + y * q; L = x * q - y * p
        return -e * e / u + u * ((a * a / r2 + w * w) / k + L * L / r2)
    S = 0 * x
    for i in range(2): S = S + P[4 * i] / 2 / np.sqrt((x - P[4 * i + 1]) ** 2 + (y - P[4 * i + 2]) ** 2 + (z - P[4 * i + 3]) ** 2)
    return (p * p + q * q + w * w) / (1 + S) ** 4 - e * e * ((1 + S) / (1 - S)) ** 2


@njit(cache=True, error_model='numpy')
def _rhs(kind, P, y, o):
    for i in range(1, 8):                             # d/dp_t is needed only for the clock
        if i == 4 and kind != PAIR: o[0] = 0; continue
        c0, c1, c2, c3, c4, c5, c6, c7 = y[0] + 0j, y[1] + 0j, y[2] + 0j, y[3] + 0j, y[4] + 0j, y[5] + 0j, y[6] + 0j, y[7] + 0j; h = 1e-30j
        if i == 1: c1 += h
        elif i == 2: c2 += h
        elif i == 3: c3 += h
        elif i == 4: c4 += h
        elif i == 5: c5 += h
        elif i == 6: c6 += h
        else: c7 += h
        d = .5e30 * H2(kind, P, c0, c1, c2, c3, c4, c5, c6, c7).imag
        if i < 4: o[4 + i] = -d
        else: o[i - 4] = d
    o[4] = 0.0
    if kind == PAIR and P[6] != 0: o[4] = -.5e30 * H2(kind, P, y[0] + 1e-30j, y[1] + 0j, y[2] + 0j, y[3] + 0j, y[4] + 0j, y[5] + 0j, y[6] + 0j, y[7] + 0j).imag


@njit(cache=True, error_model='numpy')
def near(kind, P, y):
    """Distance to the closest hole over its mass, for the step limit and the capture test."""
    x0, x1, x2 = y[1], y[2], y[3]
    if kind == KN: return math.sqrt(x0 * x0 + x1 * x1 + x2 * x2) / P[0]
    if kind == WEYL:
        b = 1e300
        for i in range(2):
            u = max(abs(x2 - P[2 * i + 1]) - P[2 * i], 0.0); b = min(b, math.sqrt(x0 * x0 + x1 * x1 + u * u) / P[2 * i])
        return b
    b = 1e300
    if kind == PAIR:
        ph = P[5] + P[6] * y[0]
        for k in range(int(P[7]), 2):
            R = P[4] * (P[1] if k == 0 else -P[0]) / (P[0] + P[1]); b = min(b, math.sqrt((x0 - R * math.cos(ph)) ** 2 + (x1 - R * math.sin(ph)) ** 2 + x2 * x2) / P[k])
        return b
    for i in range(2):
        if P[4 * i] > 0: b = min(b, math.sqrt((x0 - P[4 * i + 1]) ** 2 + (x1 - P[4 * i + 2]) ** 2 + (x2 - P[4 * i + 3]) ** 2) / P[4 * i])
    return b


@njit(cache=True, error_model='numpy')
def ray(kind, P, y, tol, rout, cap, blow):
    """Until |x| = rout going out, or captured: closer than cap (in masses of that hole) or momentum up by blow."""
    A = ((1 / 5, 0., 0., 0., 0., 0.), (3 / 40, 9 / 40, 0., 0., 0., 0.), (44 / 45, -56 / 15, 32 / 9, 0., 0., 0.),
         (19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729, 0., 0.), (9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656, 0.),
         (35 / 384, 0., 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84))
    k = np.empty((7, 8)); z = np.empty(8); e = np.empty(8); y = y.copy(); _rhs(kind, P, y, k[0]); n0 = math.sqrt(y[5] ** 2 + y[6] ** 2 + y[7] ** 2)
    R = math.sqrt(y[1] ** 2 + y[2] ** 2 + y[3] ** 2); h = -.02 * R / math.sqrt(k[0, 1] ** 2 + k[0, 2] ** 2 + k[0, 3] ** 2)
    M0 = max(P[0], P[1]) if kind == PAIR else P[0]
    for n in range(20000):
        Rs = min(R, max(near(kind, P, y) * M0, 1.0))         # position error counts against the nearest hole
        for s in range(6):
            for i in range(8):
                v = 0.0
                for j in range(s + 1): v += A[s][j] * k[j, i]
                z[i] = y[i] + h * v
            _rhs(kind, P, z, k[s + 1])
        er = 0.0; pn = math.sqrt(y[5] ** 2 + y[6] ** 2 + y[7] ** 2)
        for i in range(1, 8):
            if i == 4: continue
            v = h * (71 / 57600 * k[0, i] - 71 / 16695 * k[2, i] + 71 / 1920 * k[3, i] - 17253 / 339200 * k[4, i] + 22 / 525 * k[5, i] - 1 / 40 * k[6, i])
            er += (v / (tol * (Rs if i < 4 else pn))) ** 2
        er = math.sqrt(er / 6)
        if not er <= 1:
            h *= max(.2, .9 * er ** -.2) if er < 1e30 else .2
            if abs(h) < 1e-14: return IN, y, n
            continue
        r1 = math.sqrt(z[1] ** 2 + z[2] ** 2 + z[3] ** 2); vr = -(k[6, 1] * z[1] + k[6, 2] * z[2] + k[6, 3] * z[3])
        y[:] = z; k[0] = k[6]; R = r1; nr = near(kind, P, y)
        if nr < cap or math.sqrt(y[5] ** 2 + y[6] ** 2 + y[7] ** 2) > blow * n0: return IN, y, n
        if r1 > rout and vr > 0: return OUT, y, n
        h *= min(4.0, max(.3, .9 * (er + 1e-12) ** -.2)); sp = math.sqrt(k[0, 1] ** 2 + k[0, 2] ** 2 + k[0, 3] ** 2)
        lim = (.5 if kind != PAIR else .3) * min(nr * M0, R) / sp + .02 / sp
        if -h > lim: h = -lim
    return LOST, y, n


@njit(parallel=True, cache=True)
def _run(kind, P, Y, tol, rout, cap, blow):
    n = Y.shape[0]; st = np.empty(n, np.int64); D = np.empty((n, 3)); Z = np.empty((n, 8))
    for i in prange(n):
        st[i], y, _ = ray(kind, P, Y[i], tol, rout, cap, blow); o = np.empty(8); _rhs(kind, P, y, o); Z[i] = y
        D[i] = -o[1:4] / math.sqrt(o[1] ** 2 + o[2] ** 2 + o[3] ** 2)
    return st, D, Z


def inverse(kind, P, x, t=0.0):
    f = lambda v: H2(kind, P, *[complex(q) for q in (t, *x, *v)]).real
    I = np.eye(4); d = [f(I[i]) for i in range(4)]; g = np.diag(d)
    for i in range(4):
        for j in range(i): g[i, j] = g[j, i] = (f(I[i] + I[j]) - d[i] - d[j]) / 2
    return g


def tetrad(kind, P, x, u=None, t=0.0, axes=np.eye(3)):
    """Viewer with covariant velocity along -dt (at rest in the slicing) or given u^a; space axes by Gram-Schmidt
    on the raised gradients of the rows of axes. Returns u^a, rows e_i^a, metric."""
    gi = inverse(kind, P, x, t); g = np.linalg.inv(gi)
    if u is None: u = -gi[:, 0] / math.sqrt(-gi[0, 0])
    u = np.asarray(u, float); u = u / math.sqrt(-(u @ g @ u)); E = []
    for v in axes:
        v = gi @ np.array([0, *v]); v = v + (u @ g @ v) * u
        for e in E: v = v - (e @ g @ v) * e
        E.append(v / math.sqrt(v @ g @ v))
    return u, np.array(E), g


def trace(kind, P, x, d, u=None, axes=np.eye(3), tol=1e-9, rout=1e5, cap=1e-3, blow=300.0, t=0.0):
    """d: (n, 3) view directions on the axes. The photon's momentum is u - d."""
    P = np.asarray(P, float); u, E, g = tetrad(kind, P, x, u, t, axes); d = np.asarray(d, float); q = d.shape[:-1]; d = d.reshape(-1, 3)
    Y = np.empty((len(d), 8)); Y[:, 0] = t; Y[:, 1:4] = x; Y[:, 4:] = (u - d @ E) @ g
    st, D, Z = _run(kind, P, Y, tol, rout, cap, blow); return st.reshape(q), D.reshape(q + (3,)), Z.reshape(q + (8,))


def kerr_zamo(r, th, a, Q=0.0):
    """Position, u^a and axes (radial, theta, phi gradients) of the zero-angular-momentum viewer in Kerr-Schild
    coordinates with x, y chosen so that Boyer-Lindquist phi = 0. Returns also the turn phi_BL - phi_KS far away."""
    rp, rm = 1 + math.sqrt(1 - a * a - Q * Q), 1 - math.sqrt(1 - a * a - Q * Q)
    # ingoing Kerr-Schild azimuth: phi_KS = phi_BL + int a/Delta dr, taken zero at infinity
    ps = a / (rp - rm) * math.log((r - rp) / (r - rm)); c, s = math.cos(ps), math.sin(ps); st, ct = math.sin(th), math.cos(th)
    return np.array([(r * c - a * s) * st, (r * s + a * c) * st, r * ct])
