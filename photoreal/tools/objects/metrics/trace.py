"""One ray tracer for every space-time in spacetimes.py. EXACT equations, adaptive Dormand-Prince 5(4).
This is the truth the fast separable form (fast.py) and any GPU version are checked against.

Rays run backwards in time from the camera. The tangent is w = -u_cam + d with d the unit view direction,
so the photon's own momentum is k = -w, and for gas with four-velocity u the frequency ratio is
    g = nu_seen / nu_emitted = 1 / (w . u) .
"""
import math
import numpy as np
from numba import njit, prange
import spacetimes as S
from spacetimes import coef, h2cart

ESCAPED, CAPTURED, FARSKY, SURFACE, GAVEUP = 0, 1, 2, 3, 4
EPS = 1e-30


@njit(error_model='numpy')
def rhs(kind, P, tab, y, sg, o):
    """y = t, x, y, z, p_t, p_x, p_y, p_z."""
    if kind == S.BINARY: S.binary_rhs(P, y, o); return
    if kind >= 20:
        # 2H is quadratic in p and complex-analytic in everything: eight complex steps
        for i in range(8):
            c = [complex(v) for v in y]; c[i] += 1j * EPS
            d = .5 * h2cart(kind, P, c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7]).imag / EPS
            if i < 4: o[4 + i] = -d
            else: o[i - 4] = d
        return
    x0, x1, x2, p0, p1, p2 = y[1], y[2], y[3], y[5], y[6], y[7]; E = -y[4]
    rho = math.sqrt(x0 * x0 + x1 * x1 + x2 * x2); n0, n1, n2 = x0 / rho, x1 / rho, x2 / rho
    q = n0 * p0 + n1 * p1 + n2 * p2; L = x0 * p1 - x1 * p0; pp = p0 * p0 + p1 * p1 + p2 * p2; xp = q * rho
    A = coef(kind, P, tab, complex(rho, EPS), complex(n2), sg); B = coef(kind, P, tab, complex(rho), complex(n2, EPS), sg)
    LL = rho * rho * pp - xp * xp
    w = (E * E, 2 * E * L, L * L, q * q, 2 * q * E, 2 * q * L, LL); hr = hz = 0.
    for i in range(7): hr += A[i].imag * w[i]; hz += B[i].imag * w[i]
    hr *= .5 / EPS; hz *= .5 / EPS
    ctt, ctp, cpp, D, s, T, G = A[0].real, A[1].real, A[2].real, A[3].real, A[4].real, A[5].real, A[6].real
    a = D * q + s * E + T * L; b = ctp * E + cpp * L + q * T; r2 = rho * rho
    o[0] = -(ctt * E + ctp * L + q * s)
    o[1] = a * n0 + G * (r2 * p0 - xp * x0) - b * x1; o[2] = a * n1 + G * (r2 * p1 - xp * x1) + b * x0; o[3] = a * n2 + G * (r2 * p2 - xp * x2)
    o[4] = 0.; k = a / rho
    o[5] = -(hr * n0 - hz * n2 * n0 / rho + k * (p0 - q * n0) + b * p1 + G * (pp * x0 - xp * p0))
    o[6] = -(hr * n1 - hz * n2 * n1 / rho + k * (p1 - q * n1) - b * p0 + G * (pp * x1 - xp * p1))
    o[7] = -(hr * n2 + hz * (1 - n2 * n2) / rho + k * (p2 - q * n2) + G * (pp * x2 - xp * p2))


@njit(error_model='numpy')
def hamiltonian(kind, P, tab, y, sg):
    """2H (zero for light, -1 for a unit mass)."""
    if kind >= 20: return h2cart(kind, P, y[0] + 0j, y[1] + 0j, y[2] + 0j, y[3] + 0j, y[4] + 0j, y[5] + 0j, y[6] + 0j, y[7] + 0j).real
    x, p = y[1:4], y[5:8]; E = -y[4]; rho = math.sqrt((x * x).sum()); q = (x * p).sum() / rho; L = x[0] * p[1] - x[1] * p[0]
    C = coef(kind, P, tab, complex(rho), complex(x[2] / rho), sg); LL = rho * rho * (p * p).sum() - (q * rho)**2
    return (C[0] * E * E + 2 * C[1] * E * L + C[2] * L * L + C[3] * q * q + 2 * q * (C[4] * E + C[5] * L) + C[6] * LL).real


@njit(error_model='numpy')
def dp5(kind, P, tab, y, h, k, sg, y1, e):
    """One Dormand-Prince step. k[0] holds the derivative at y on entry; k[6] at y1 on exit."""
    A = ((1 / 5, 0., 0., 0., 0., 0.), (3 / 40, 9 / 40, 0., 0., 0., 0.), (44 / 45, -56 / 15, 32 / 9, 0., 0., 0.),
         (19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729, 0., 0.), (9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656, 0.),
         (35 / 384, 0., 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84))
    for s in range(6):
        for i in range(8):
            v = 0.
            for j in range(s + 1): v += A[s][j] * k[j, i]
            y1[i] = y[i] + h * v
        rhs(kind, P, tab, y1, sg, k[s + 1])
    for i in range(8):
        e[i] = h * (71 / 57600 * k[0, i] - 71 / 16695 * k[2, i] + 71 / 1920 * k[3, i] - 17253 / 339200 * k[4, i] + 22 / 525 * k[5, i] - 1 / 40 * k[6, i])


@njit(error_model='numpy')
def flip_nut(P, y, sg):
    """Change NUT gauge when the ray goes to the other half of the axis: t' = t -+ 4 l phi."""
    x2 = y[1]**2 + y[2]**2; k = 4 * P[8] * sg * y[4] / P[11] / x2
    y[5] -= k * y[2]; y[6] += k * y[1]
    y[0] -= 4 * P[8] / P[11] * sg * math.atan2(y[2], y[1])


@njit(error_model='numpy')
def ray(kind, P, tab, y0, opt, hits, path):
    """opt: 0 tol, 1 capture radius, 2 sky radius, 3 disc inner, 4 disc outer, 5 max steps, 6 surface radius,
    7 surface oblateness, 8 first step, 9 capture excess for moving holes. All radii in the chart's rho.
    hits[j] = (rho, phi, t, p_t, L_z). Returns status, final state, steps, evaluations, gauge sign, smallest rho."""
    y = y0.copy(); k = np.empty((7, 8)); y1 = np.empty(8); e = np.empty(8); yh = np.empty(8); kh = np.empty((7, 8))
    tol = opt[0]; sg = 1. if y[3] >= 0 else -1.; nut = kind == S.PD and P[8] != 0
    if nut and sg < 0: flip_nut(P, y, 1.)
    rhs(kind, P, tab, y, sg, k[0]); ev = 1; nh = 0; near = 1e30; far = P[0] / opt[2] if P[0] != 0 else 0.
    rho = math.sqrt(y[1]**2 + y[2]**2 + y[3]**2)
    v = math.sqrt(k[0, 1]**2 + k[0, 2]**2 + k[0, 3]**2); h = opt[8] * rho / v; n = 0; p0 = abs(y[4]); pi = math.sqrt(y[4]**2 + y[5]**2 + y[6]**2 + y[7]**2)
    while n < opt[5]:
        dp5(kind, P, tab, y, h, k, sg, y1, e); ev += 6; n += 1
        r1 = math.sqrt(y1[1]**2 + y1[2]**2 + y1[3]**2); sp = tol * (p0 + math.sqrt(y[5]**2 + y[6]**2 + y[7]**2)); sx = tol * min(rho, r1); er = 0.
        for i in range(1, 8):
            if i != 4: er += (e[i] / (sx if i < 4 else sp))**2
            elif kind >= 20: er += (e[i] / sp)**2
        er = math.sqrt(er / 6)
        if not er < 1e30: h *= .2; n_ok = False
        else: n_ok = er <= 1
        if not n_ok:
            h *= max(.2, .9 * er**-.2) if er < 1e30 else 1.
            if abs(h) * v < 1e-13 * rho: return CAPTURED, y, n, ev, sg, near
            continue
        # disc crossing: solve for the step that lands on the plane
        if nh < hits.shape[0] and y[3] * y1[3] < 0 and opt[4] > 0:
            a = h * y[3] / (y[3] - y1[3]); kh[0] = k[0]; hh = a
            for _ in range(8):
                dp5(kind, P, tab, y, hh, kh, sg, yh, e); ev += 6; d = yh[3] / kh[6, 3]; hh -= d
                if abs(d) < 1e-12 * abs(h): break
            rd = math.sqrt(yh[1]**2 + yh[2]**2)
            if opt[3] < rd < opt[4]:
                hits[nh, 0] = rd; hits[nh, 1] = math.atan2(yh[2], yh[1]); hits[nh, 2] = yh[0]; hits[nh, 3] = yh[4]
                hits[nh, 4] = yh[1] * yh[6] - yh[2] * yh[5]
                if nut and sg < 0: hits[nh, 4] -= 4 * P[8] / P[11] * yh[4]
                nh += 1
        if opt[2] < 1e4 and r1 > opt[2] > rho:  # a sky at finite distance must be hit exactly or step lengths show as rings
            kh[0] = k[0]; hh = h * (opt[2] - rho) / (r1 - rho)
            for _ in range(6):
                dp5(kind, P, tab, y, hh, kh, sg, yh, e); ev += 6; r1 = math.sqrt(yh[1]**2 + yh[2]**2 + yh[3]**2)
                d = (r1 - opt[2]) * r1 / (kh[6, 1] * yh[1] + kh[6, 2] * yh[2] + kh[6, 3] * yh[3]); hh -= d
                if abs(d) < 1e-10 * abs(h): break
            y1[:] = yh; k[6] = kh[6]; r1 = opt[2] * (1 + 1e-12)
        if opt[6] > 0 and r1 < opt[6] * (1 + opt[7] * (y1[3] / r1)**2):  # land on the star's surface: false position (Illinois)
            kh[0] = k[0]; a, b = 0., h; fa = rho - opt[6] * (1 + opt[7] * (y[3] / rho)**2); fb = r1 - opt[6] * (1 + opt[7] * (y1[3] / r1)**2); side = 0
            for _ in range(40):
                hh = b - fb * (b - a) / (fb - fa); dp5(kind, P, tab, y, hh, kh, sg, yh, e); ev += 6; r2 = math.sqrt(yh[1]**2 + yh[2]**2 + yh[3]**2); f = r2 - opt[6] * (1 + opt[7] * (yh[3] / r2)**2)
                if abs(f) < 1e-10 * r2: break
                if f > 0:
                    a, fa = hh, f
                    if side == 1: fb *= .5
                    side = 1
                else:
                    b, fb = hh, f
                    if side == -1: fa *= .5
                    side = -1
            return SURFACE, yh, n, ev, sg, near
        y[:] = y1; k[0] = k[6]; rho = r1; near = min(near, rho); v = math.sqrt(k[0, 1]**2 + k[0, 2]**2 + k[0, 3]**2)
        if path.shape[0] > n: path[n, :8] = y
        vr = k[0, 1] * y[1] + k[0, 2] * y[2] + k[0, 3] * y[3]
        if rho < opt[1]: return CAPTURED, y, n, ev, sg, near
        if opt[6] > 0 and rho < opt[6] * (1 + opt[7] * (y[3] / rho)**2): return SURFACE, y, n, ev, sg, near
        if rho > opt[2] and vr > 0: return ESCAPED, y, n, ev, sg, near
        if rho < far and vr < 0: return FARSKY, y, n, ev, sg, near
        if opt[9] > 0 and math.sqrt(y[5]**2 + y[6]**2 + y[7]**2) > opt[9] * pi: return CAPTURED, y, n, ev, sg, near
        if nut and y[3] * sg < -.1 * rho: flip_nut(P, y, sg); sg = -sg; rhs(kind, P, tab, y, sg, k[0]); ev += 1
        h *= min(5., max(.3, .9 * (er + 1e-12)**-.2))
        lim = .5 * rho / v  # never jump over the hole
        if h > lim: h = lim
    return GAVEUP, y, n, ev, sg, near


@njit(parallel=True, error_model='numpy')
def _batch(kind, P, tab, Y, opt, nh):
    n = Y.shape[0]; st = np.empty(n, np.int64); out = np.empty((n, 8)); steps = np.empty(n, np.int64); ev = np.empty(n, np.int64)
    H = np.zeros((n, nh, 5)); D = np.empty((n, 3)); near = np.empty(n); sgs = np.empty(n); no = np.empty((0, 8))
    for i in prange(n):
        st[i], y, steps[i], ev[i], sgs[i], near[i] = ray(kind, P, tab, Y[i], opt, H[i], no); out[i] = y
        o = np.empty(8); rhs(kind, P, tab, y, sgs[i], o); d = o[1:4].copy()
        if st[i] == FARSKY: x = y[1:4]; d -= 2 * (d * x).sum() / (x * x).sum() * x  # inversion is an isometry of directions
        D[i] = d / math.sqrt((d * d).sum())
    return st, out, steps, ev, H, D, near, sgs


class Result:
    def __init__(s, t): s.status, s.y, s.steps, s.evals, s.hits, s.dir, s.near, s.sg = t


def options(m, tol=1e-9, sky=None, disc=(0, 0), steps=20000, surface=(0, 0), capture=None):
    if sky is None: sky = 1e5 if m.flat else 60.
    if m.kind == S.PD and m.P[6] < 0 and not m.flat: sky = min(sky, .98 * m.horizons()[0])  # inside the cosmological horizon
    ex = 0.
    if capture is None:
        h = m.horizons() if m.kind < 20 and m.kind != S.BAKED else []
        if m.kind == S.PD and m.P[6] < 0 and h: h = h[1:]; ex = 0.  # outermost zero is the cosmological or acceleration horizon
        if m.kind == S.BAKED: capture = 1.0001 / m.P[6]
        elif m.kind == S.QUASIKERR: capture = 2.2  # the exterior solution breaks down at r = 2; it belongs outside a star
        elif h and m.P[1] < 0:  # falling-in slicing: rays from the hole's past pile up on a horizon with growing momentum
            capture, ex = .01, 3e3
        elif m.kind in (S.JP, S.KRZ):  # not regular at the horizon; and with a deviation the horizon may be open or missing
            capture = 1.01 * max(h[0] if h else 0., 1 + math.sqrt(max(1 - m.P[3]**2, 0)))
        elif h: capture = h[0] * (.98 if m.P[1] > 0 else 1.0005)
        elif m.kind == S.KERRSCHILD: capture = (1 + math.sqrt(max(1 - m.P[3]**2, 0))) * .95
        elif m.kind == S.VAIDYA: capture, ex = .5 * min(m.P[2], m.P[3]), 300.
        elif m.kind in (S.BINARY, S.MP, S.WEAK): capture, ex = 0., 60.
        elif m.kind == S.STATIC and m.P[2] == S.JNW: capture = 2 / m.P[4] * 1.0005
        elif m.kind == S.STATIC or m.kind == S.WORMHOLE: capture = 0.
        else: capture = .02 if m.P[0] == 0 else 0.
    return np.array([tol, capture, sky, disc[0], disc[1], steps, surface[0], surface[1], .02, ex])


def trace(m, Y, tol=1e-9, nh=3, **k):
    return Result(_batch(m.kind, m.P, m.tab, np.ascontiguousarray(Y, float), options(m, tol, **k), nh))


def path(m, y0, tol=1e-9, n=4000, **k):
    p = np.full((n, 8), np.nan); p[0] = y0
    r = ray(m.kind, m.P, m.tab, np.array(y0, float), options(m, tol, **k), np.zeros((3, 5)), p); return r, p[np.isfinite(p[:, 0])]


# ---- observers ---------------------------------------------------------------------------------------

def inverse_at(m, x, t=0.):
    """g^{ab} at Cartesian x, from the quadratic form itself."""
    sg = 1. if x[2] >= 0 else -1.; f = lambda p: hamiltonian(m.kind, m.P, m.tab, np.array([t, *x, *p], float), 1. if m.kind != S.PD else 1.)
    I = np.eye(4); d = [f(I[i]) for i in range(4)]; g = np.diag(d)
    for i in range(4):
        for j in range(i): g[i, j] = g[j, i] = (f(I[i] + I[j]) - d[i] - d[j]) / 2
    return g


def azimuth_offset(m, rho):
    """phi(chart) - phi(Boyer-Lindquist) = int_inf^rho T/D: keeps the sky lined up between slicings."""
    if m.kind >= 20 or m.P[1] == 0 or not m.flat or any(rho <= h for h in m.horizons()): return 0.
    x, w = np.polynomial.legendre.leggauss(80); u = (x + 1) / 2 / rho; w = w / 2 / rho; tot = 0
    for ui, wi in zip(u, w): c = m.coef(1 / ui); tot -= wi * (c[5] / c[3]).real / ui**2
    return tot


def dot(g, a, b): return a @ g @ b


def tetrad(m, x, frame='static', omega=0., E=1., t=0., boost=None):
    """Camera frame at Cartesian x. frame: 'static', 'zamo', 'circular' (angular rate omega), 'fall' (energy E, no spin
    momentum, no polar momentum). boost: extra velocity in units of c along (r, theta, phi).
    Returns u and unit vectors along increasing r, theta, phi, and the covariant metric."""
    x = np.array(x, float); gi = inverse_at(m, x, t); g = np.linalg.inv(gi); r = np.linalg.norm(x); n = x / r; s = math.hypot(n[0], n[1])
    # the radial axis is the raised GRADIENT of r. The coordinate vector d/dr tilts by a/r between slicings
    # and would slide the whole picture sideways by about one spin length
    dr = n if m.kind != S.KERRSCHILD else np.array([S.ks_null(*(x + 1e-30j * v), m.P[3])[0].imag / 1e-30 for v in np.eye(3)])
    er = gi @ np.array([0, *dr]); ph = np.array([0, -x[1], x[0], 0]) if s > 1e-12 else np.array([0, 0, 1., 0])
    th = np.array([0, n[2] * n[0] / s, n[2] * n[1] / s, -s]) if s > 1e-12 else np.array([0, 1., 0, 0])
    tt = np.array([1., 0, 0, 0])
    if frame == 'fall':
        p = np.zeros(4); p[0] = -E; q = np.array([0, *n])  # covector: -E dt + k dr
        a, b, c = q @ gi @ q, 2 * p @ gi @ q, p @ gi @ p + 1; rt = math.sqrt(max(b * b - 4 * a * c, 0))
        best = None
        for sn in (1, -1):
            k = (-b + sn * rt) / (2 * a) if abs(a) > 1e-12 else -c / b
            v = gi @ (p + k * q)
            if best is None or v[1:] @ n < best[1:] @ n: best = v  # the infalling root; time order cannot pick it inside
        u = best
    else:
        if frame == 'zamo': omega = -dot(g, tt, ph) / dot(g, ph, ph)
        u = tt + omega * ph; q = -dot(g, u, u)
        if q <= 0: raise ValueError('no such observer here')
        u = u / math.sqrt(q)
    B = []
    for v in (er, th, ph):
        v = v + dot(g, u, v) * u
        for b in B: v = v - dot(g, b, v) * b
        B.append(v / math.sqrt(dot(g, v, v)))
    if boost is not None:
        b = np.array(boost, float); v2 = b @ b
        if v2 > 0:
            ga = 1 / math.sqrt(1 - v2); u2 = ga * (u + sum(bi * e for bi, e in zip(b, B)))
            B = [e + ga * bi * u + (ga - 1) * bi / v2 * sum(bj * f for bj, f in zip(b, B)) for bi, e in zip(b, B)]; u = u2
    return u, B, g


def launch(m, x, d, t=0., **k):
    """States for view directions d (..., 3) along (radial out, theta, phi) of the camera frame."""
    u, B, g = tetrad(m, x, t=t, **k); d = np.asarray(d, float).reshape(-1, 3)
    w = -u + d @ np.array(B); p = w @ g; Y = np.empty((len(d), 8)); Y[:, 0] = t; Y[:, 1:4] = x; Y[:, 4:] = p
    return Y


def place(m, r, theta, phi=0.):
    """Cartesian chart position of the event with Boyer-Lindquist-like (r, theta, phi)."""
    c = m.P[0] if m.kind < 20 else 0; rho = (r + math.sqrt(r * r + 4 * c)) / 2; ph = phi + azimuth_offset(m, rho); s = math.sin(theta)
    if m.kind == S.KERRSCHILD:
        a = m.P[3]; sg = m.P[4]; rp, rm = 1 + math.sqrt(1 - a * a), 1 - math.sqrt(1 - a * a)
        ps = phi + sg * (a / (rp - rm) * math.log((r - rp) / (r - rm)) if a else 0)
        return np.array([(r * math.cos(ps) - sg * a * math.sin(ps)) * s, (r * math.sin(ps) + sg * a * math.cos(ps)) * s, r * math.cos(theta)])
    return rho * np.array([s * math.cos(ph), s * math.sin(ph), math.cos(theta)])


def image_dirs(nx, ny, half, dist, look=(0., 0.)):
    """View directions for an image whose half-width at the hole's distance is `half`: right = +phi side of the
    camera seen with the spin axis up, up = -theta."""
    px = 2 * half / nx; y, x = np.mgrid[0:ny, 0:nx]; a = ((x + .5) - nx / 2) * px / dist + look[0]; b = (ny / 2 - (y + .5)) * px / dist + look[1]
    d = np.stack([-np.ones_like(a), -b, a], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)


# ---- joining the weak field ------------------------------------------------------------------------------

def leave(m, y, sg=1.):
    """State -> what the ordinary march wants: position with the radius made isotropic (r -> (r - M + sqrt(r^2 - 2 M r))/2,
    which is where flat straight lines and the first-order kick are most accurate), unit direction in the frame of the
    observer at rest there, and p_t. The direction is chart-free."""
    x = y[1:4]; u, B, g = tetrad(m, x, t=y[0]); d = np.array([y[4:] @ b for b in B]); d /= np.linalg.norm(d); n = x / np.linalg.norm(x)
    if m.kind < 20:
        c = m.P[0]; rho = np.linalg.norm(x); ph = math.atan2(x[1], x[0]) - azimuth_offset(m, rho); s = math.hypot(n[0], n[1]); n = np.array([s * math.cos(ph), s * math.sin(ph), n[2]])
        r = rho - c / rho; M = mass(m); R = (r - M + math.sqrt(max(r * r - 2 * M * r, 0))) / 2
    else: R = np.linalg.norm(x)
    s = math.hypot(n[0], n[1]); ph = np.array([-n[1], n[0], 0]) / s; th = np.array([n[2] * n[0] / s, n[2] * n[1] / s, -s]); return R * n, d[0] * n + d[1] * th + d[2] * ph, y[4]


def mass(m):
    """Mass felt far away: half the 1/r part of -g_tt."""
    if m.kind >= 20: return float(m.P[2]) if m.kind == S.KERRSCHILD else float('nan')
    r = 1e7; return float((1 + m.cov(r)[0].real) * r / 2) if m.flat else float('nan')


def far_kick(m, b=3000.):
    """(first, second, spin): bend = first/b + (second -+ spin)/b^2 for light far outside, - for light going round with the
    spin. Measured by tracing two rays in 64-bit when a slider moves, so it holds for every flat metric without a formula."""
    far = 1e7; x = np.array([far, 0, 0.]); o = []; m = m.with_chart(0.) if m.kind < 20 else m  # the null slicing turns the azimuth by a/far
    for s in (1, -1):
        Y = launch(m, x, [[-math.sqrt(1 - (b / far)**2), 0, s * b / far]]); L = abs(Y[0, 1] * Y[0, 6] / Y[0, 4]); R = trace(m, Y, 1e-13, sky=far)
        o.append((b / far - s * math.atan2(R.dir[0, 1], -R.dir[0, 0]), L))
    M = mass(m); q = [(a - 4 * M / L) * L * L for a, L in o]; k3 = 128 / 3 * M**3 / b; return 4 * M, (q[0] + q[1]) / 2 - k3, (q[0] - q[1]) / 2
