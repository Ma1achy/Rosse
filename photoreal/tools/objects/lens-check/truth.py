"""Where a ray really goes round one hole. Written from published formulas; shares no code with any renderer.

Kerr-Newman (mass 1, spin a, charge Q; a = Q = 0 is Schwarzschild), Boyer-Lindquist coordinates.
  Constants and the zero-angular-momentum viewer    Bardeen, Press & Teukolsky 1972
  Radial and polar equations in Mino time           Carter 1968; Mino 2003
  Polar motion and its phi integral, closed form    Gralla & Lupsasca 2020 (elliptic F, Pi, sn)
  Radial integrals                                  Gauss-Legendre after the turning point (or the nearly
                                                    double root) is mapped away: converges to rounding
  Schwarzschild sweep                               Darwin 1959, by Carlson R_F (DLMF 19.29.4)
  Shadow edge                                       Synge 1966; Bardeen 1973; Grenzebach et al. 2014

View direction s is a unit vector (outward radial, theta, phi) in the viewer's own frame: the way the
viewer LOOKS. The photon moves along -s. The true spin is used; nothing is reversed by hand:
the photon is followed back from (r0, th0, phi 0) and phi_source = -(phi gained by the photon).
"""
import math
import numpy as np
from numba import njit, prange
from scipy.special import elliprf

GX, GW = np.polynomial.legendre.leggauss(64)
OUT, IN = 0, 1


# ---- Carlson and Jacobi, real ---------------------------------------------------------------------
@njit(cache=True)
def rf(x, y, z):
    for _ in range(60):
        l = math.sqrt(x * y) + math.sqrt(y * z) + math.sqrt(z * x)
        x, y, z = (x + l) / 4, (y + l) / 4, (z + l) / 4
        m = (x + y + z) / 3
        X, Y = 1 - x / m, 1 - y / m; Z = -X - Y
        if max(abs(X), abs(Y), abs(Z)) < 3e-4: break
    a, b = X * Y - Z * Z, X * Y * Z
    return (1 - a / 10 + b / 14 + a * a / 24 - 3 * a * b / 44) / math.sqrt(m)


@njit(cache=True)
def rc(x, y):
    if x < y: return math.acos(min(math.sqrt(x / y), 1.0)) / math.sqrt(y - x) if y - x > 1e-9 * y else (1 + (y - x) / (3 * y)) / math.sqrt(y) + (y - x) ** 2 / (5 * y ** 2.5)
    return math.acosh(math.sqrt(x / y)) / math.sqrt(x - y) if x - y > 1e-9 * x else 1 / math.sqrt(y) * (1 - (x - y) / (3 * y))


@njit(cache=True)
def rj(x, y, z, p):
    s = 0.0; f = 1.0
    for _ in range(80):
        sx, sy, sz, sp = math.sqrt(x), math.sqrt(y), math.sqrt(z), math.sqrt(p)
        l = sx * sy + sy * sz + sz * sx
        d = (sp + sx) * (sp + sy) * (sp + sz)
        e = (p - x) * (p - y) * (p - z) / (d * d)
        s += 6 * f / d * rc(1.0, 1 + e); f /= 4
        x, y, z, p = (x + l) / 4, (y + l) / 4, (z + l) / 4, (p + l) / 4
        A = (x + y + z + 2 * p) / 5
        X, Y, Z = 1 - x / A, 1 - y / A, 1 - z / A; P = -(X + Y + Z) / 2
        if max(abs(X), abs(Y), abs(Z), abs(P)) < 3e-4: break
    E2 = X * Y + X * Z + Y * Z - 3 * P * P; E3 = X * Y * Z + 2 * E2 * P + 4 * P ** 3
    E4 = (2 * X * Y * Z + E2 * P + 3 * P ** 3) * P; E5 = X * Y * Z * P * P
    return f * A ** -1.5 * (1 - 3 * E2 / 14 + E3 / 6 + 9 * E2 * E2 / 88 - 3 * E4 / 22 - 9 * E2 * E3 / 52 + 3 * E5 / 26) + s


@njit(cache=True)
def F_Pi(ch, m, w):
    """F(chi|m) and Pi for any chi, m <= 1. w = 1 - n is passed so that n near 1 keeps its digits."""
    N = math.floor(ch / math.pi + 0.5); c = ch - N * math.pi
    s, k = math.sin(c), math.cos(c); k2 = k * k; y = k2 + (1 - m) * s * s; p = k2 + w * s * s
    f = s * rf(k2, y, 1.0); g = f + (1 - w) / 3 * s ** 3 * rj(k2, y, 1.0, p)
    if N != 0:
        K = rf(0.0, 1 - m, 1.0); f += 2 * N * K; g += 2 * N * (K + (1 - w) / 3 * rj(0.0, 1 - m, 1.0, w))
    return f, g


@njit(cache=True)
def amplitude(x, m):
    """am(x|m) for m <= 1: arithmetic-geometric mean, 0 <= m <= 1; imaginary modulus below 0."""
    if m < 0:
        q = 1 - m; K = rf(0.0, q, 1.0); N = math.floor(x / (2 * K) + 0.5); r = x - 2 * N * K
        ph = amplitude(r * math.sqrt(q), -m / q)
        s, c = math.sin(ph), math.cos(ph); d = math.sqrt(1 + m / q * s * s)
        return N * math.pi + math.atan2(s / d / math.sqrt(q), c / d)
    a = 1.0; b = math.sqrt(1 - m); C = np.empty(40); A = np.empty(40); n = 0; c = math.sqrt(m)
    A[0] = a; C[0] = c
    while abs(c) > 1e-16 and n < 38:
        a, b, c = (a + b) / 2, math.sqrt(a * b), (a - b) / 2; n += 1; A[n] = a; C[n] = c
    ph = 2.0 ** n * a * x
    for i in range(n, 0, -1): ph = (ph + math.asin(max(min(C[i] / A[i] * math.sin(ph), 1.0), -1.0))) / 2
    return ph


# ---- the viewer ---------------------------------------------------------------------------------
@njit(cache=True)
def zamo(r, th, a, Q):
    """(alpha, omega, sqrt g_phiphi, sqrt Sigma, sqrt Delta)."""
    s, c = math.sin(th), math.cos(th)
    S = r * r + a * a * c * c; D = r * r - 2 * r + a * a + Q * Q; A = (r * r + a * a) ** 2 - D * a * a * s * s
    return math.sqrt(D * S / A), a * (2 * r - Q * Q) / A, math.sqrt(A / S) * s, math.sqrt(S), math.sqrt(D)


@njit(cache=True)
def constants(r, th, a, Q, s):
    """lambda = L/E, eta = Carter/E^2, local energy over energy at infinity, for the photon seen along s."""
    al, om, gp, rS, rD = zamo(r, th, a, Q)
    w = 1 / (al - om * gp * s[2])                    # 1 = w (alpha + omega sqrt(gpp) (-s_phi))
    lam = -gp * s[2] * w; pt = rS * s[1] * w
    ct = math.cos(th) / math.sin(th)
    return lam, pt * pt + lam * lam * ct * ct - a * a * math.cos(th) ** 2, w


@njit(cache=True)
def quartic(lam, eta, a, Q):
    """R(r)/r^4 in u = 1/r: coefficients of u^0..u^4 and the four roots (complex), polished."""
    k = eta + (lam - a) ** 2
    q = np.array([1.0, 0.0, a * a - eta - lam * lam, 2 * k, -a * a * eta - Q * Q * k])
    n = 4 if abs(q[4]) > 1e-13 * abs(q[3]) else 3
    z = np.roots((q[:n + 1][::-1]).astype(np.complex128))
    for i in range(n):
        for _ in range(3):
            x = z[i]; f = q[0] + x * x * (q[2] + x * (q[3] + x * q[4])); g = x * (2 * q[2] + x * (3 * q[3] + 4 * x * q[4]))
            if abs(g) < 1e-9 * (abs(q[2] * x) + abs(q[3] * x * x)): break       # nearly double: leave it
            z[i] = x - f / g
    return q, z


@njit(cache=True)
def _seg(q, z, it, ua, ub, a, Q, lam):
    """Integrals of du/sqrt(Q) and of the radial phi rate over ua..ub. it: index of the real root just
    above ub, or -1. Returns (tau, phi)."""
    if ub <= ua: return 0.0, 0.0
    if it >= 0:                                      # is a complex pair closer to the interval than the real root?
        for j in range(len(z)):
            x = z[j].real
            if abs(z[j].imag) > 1e-12 * abs(x) and math.hypot(z[j].imag, max(ua - x, x - ub, 0.0)) < z[it].real - ub: it = -1; break
    def_ = a * a + Q * Q
    t = p = 0.0
    if it >= 0:
        ut = z[it].real; dl = 1e300
        for j in range(len(z)):
            if j != it: dl = min(dl, abs(z[j] - z[it]))
        dl = math.sqrt(max(dl, 1e-26))
        w0 = math.asinh(math.sqrt(max(ut - ub, 0.0)) / dl); w1 = math.asinh(math.sqrt(ut - ua) / dl)
        # Q = (ut - u) G(u); synthetic division
        n = len(z); g3 = -q[4]; g2 = -(q[3] + ut * q[4]); g1 = -(q[2] + ut * (q[3] + ut * q[4])); g0 = ut * g1
    else:
        c = 0.5 * (ua + ub); e = 0.5 * (ub - ua); best = 1e300
        for j in range(len(z)):
            x = z[j].real; y = abs(z[j].imag)
            if y == 0 and x < 0: continue
            d = y / (ub - ua) + max(ua - x, x - ub, 0.0) / (ub - ua)
            if d < best and y > 0: best = d; c = x; e = y
        w0 = math.asinh((ua - c) / e); w1 = math.asinh((ub - c) / e)
    P = 1 + int(abs(w1 - w0) / 6)
    for k in range(P):
        A = w0 + (w1 - w0) * k / P; H = 0.5 * (w1 - w0) / P
        for i in range(64):
            w = A + H * (1 + GX[i])
            if it >= 0:
                s = dl * math.sinh(w); u = ut - s * s
                f = 2 * dl * math.cosh(w) / math.sqrt(max(g0 + u * (g1 + u * (g2 + u * g3)), 1e-300))
            else:
                u = c + e * math.sinh(w); f = e * math.cosh(w) / math.sqrt(max(q[0] + u * u * (q[2] + u * (q[3] + u * q[4])), 1e-300))
            f *= H * GW[i]; t += f
            if a != 0: p += f * a * u * (2 - (Q * Q + a * lam) * u) / (1 - 2 * u + def_ * u * u)
    return t, p


@njit(cache=True)
def polar(tau, z0, pt, lam, eta, a):
    """cos(theta) and lambda * int dtau/sin^2 after Mino time tau from z0. pt = d(cos theta)/dtau at
    the start, kept separately because near the pole it cannot be had from z0 without losing digits."""
    up = pt > 0
    if abs(lam) < 1e-13: lam = 1e-13
    if abs(z0) < 1e-12: z0 = 0.0
    B = a * a + eta + lam * lam; w1 = 2 * lam * lam / (B + math.sqrt(max(B * B - 4 * a * a * lam * lam, 0.0))); vp = max(1 - w1, 1e-30)
    if eta > 0:
        G = eta / vp; m = -a * a * vp / G
        c0 = math.atan2(z0 / math.sqrt(vp), pt / math.sqrt(vp * G * (1 - m * min(z0 * z0 / vp, 1.0))))
        f0, p0 = F_Pi(c0, m, w1); c1 = amplitude(f0 + math.sqrt(G) * tau, m); _, p1 = F_Pi(c1, m, w1)
        return math.sqrt(vp) * math.sin(c1), lam * (p1 - p0) / math.sqrt(G)
    # eta <= 0: stays on one side of the equator, z^2 = v+ - (v+ - v-) sin^2 chi
    vm = max(-eta / (a * a * vp), 0.0); m = min(1 - vm / vp, 1.0); sg = 1.0 if z0 > 0 else -1.0; G = a * a * vp
    # dz/dtau = -(v+ - v-) sin cos sqrt(G (1 - m sin^2)) / z
    c2 = min(max((z0 * z0 - vm) / max(vp - vm, 1e-300), 0.0), 1.0); sn = pt * z0 / max((vp - vm) * math.sqrt(max(c2 * G * z0 * z0 / vp, 1e-300)), 1e-300)
    c0 = -math.atan2(sn, math.sqrt(c2))
    w = 1 + (vp - vm) / w1
    f0, p0 = F_Pi(c0, m, w); c1 = amplitude(f0 + math.sqrt(G) * tau, m); _, p1 = F_Pi(c1, m, w)
    return sg * math.sqrt(max(vp - (vp - vm) * math.sin(c1) ** 2, 0.0)), lam * (p1 - p0) / (math.sqrt(G) * w1)


@njit(cache=True)
def follow(r0, th0, a, Q, lam, eta, outward, pt):
    """Back along the photon to infinity: status, cos(theta), phi of the source, Mino time, least 1/r of return."""
    if abs(eta) < 1e-16 and abs(math.cos(th0)) < 1e-12: eta = 1e-16                    # motion in the equator itself
    q, z = quartic(lam, eta, a, Q); u0 = 1 / r0
    uh = 1 / (1 + math.sqrt(max(1 - a * a - Q * Q, 0.0)))
    it = -1; tol = 1e-11
    for j in range(len(z)):
        x = z[j].real
        if abs(z[j].imag) < 1e-12 * abs(x) and x > 0:
            if x < u0 * (1 - tol) :
                if outward: return IN, 0.0, 0.0, 0.0, 0.0
                continue
            if it < 0 or x < z[it].real: it = j
    if outward: t, p = _seg(q, z, it, 0.0, u0, a, Q, lam)
    else:
        if it < 0 or z[it].real > uh: return IN, 0.0, 0.0, 0.0, 0.0
        ut = z[it].real; t, p = _seg(q, z, it, 0.0, ut, a, Q, lam); t2, p2 = _seg(q, z, it, min(u0, ut), ut, a, Q, lam); t += t2; p += p2
    zz, g = polar(t, math.cos(th0), pt, lam, eta, a)
    return OUT, zz, -(g + p), t, (z[it].real if it >= 0 else u0)


@njit(cache=True)
def zdot(r, th, a, s, w):
    """d(cos theta)/d(Mino time) going back along the photon."""
    return -math.sqrt(r * r + (a * math.cos(th)) ** 2) * s[1] * w * math.sin(th)


@njit(cache=True)
def sky1(r0, th0, a, Q, s):
    lam, eta, w = constants(r0, th0, a, Q, s)
    st, zz, ph, t, um = follow(r0, th0, a, Q, lam, eta, s[0] > 0, zdot(r0, th0, a, s, w))
    n = math.sqrt(max(1 - zz * zz, 0.0))
    return st, n * math.cos(ph), n * math.sin(ph), zz, w


@njit(parallel=True, cache=True)
def _sky(r0, th0, a, Q, S):
    n = S.shape[0]; st = np.empty(n, np.int64); D = np.empty((n, 3)); W = np.empty(n)
    for i in prange(n): st[i], D[i, 0], D[i, 1], D[i, 2], W[i] = sky1(r0, th0, a, Q, S[i])
    return st, D, W


def frame(th0):
    """Radial, theta, phi unit vectors at phi = 0, as Cartesian rows with the spin along z."""
    s, c = math.sin(th0), math.cos(th0)
    return np.array([[s, 0, c], [c, 0, -s], [0, 1.0, 0]])


def sky(r0, th0, d, a=0.0, Q=0.0):
    """d (..., 3): Cartesian view directions of the zero-angular-momentum viewer at phi = 0.
    Returns (status, Cartesian direction of the far source, local energy / energy at infinity)."""
    d = np.asarray(d, float); S = d.reshape(-1, 3) @ frame(max(th0, 1e-7)).T
    st, D, W = _sky(float(r0), max(float(th0), 1e-7), float(a), float(Q), np.ascontiguousarray(S))
    return st.reshape(d.shape[:-1]), D.reshape(d.shape), W.reshape(d.shape[:-1])


# ---- hits on the equatorial plane ----------------------------------------------------------------
@njit(cache=True)
def _u_at(q, z, a, Q, lam, u0, outward, it, tw):
    """1/r after Mino time tw going back; 0 if already at infinity, -1 if inside the horizon. Bisection on
    the monotone tau(u), then Newton."""
    uh = 1 / (1 + math.sqrt(max(1 - a * a - Q * Q, 0.0))); turn = it >= 0 and z[it].real < uh and not outward
    top = z[it].real if turn else uh * (1 - 1e-12)
    if not outward:
        t, _ = _seg(q, z, it if turn else -1, u0, top, a, 0.0, lam) if True else (0.0, 0.0)
        if tw <= t: lo, hi, sg, base = u0, top, 1, 0.0
        elif not turn: return -1.0, 1, 0.0
        else: lo, hi, sg, base = 0.0, top, -1, t
    else: lo, hi, sg, base = 0.0, u0, -1, 0.0
    tw -= base; k = it if (turn or outward) else -1
    if sg < 0:
        t, _ = _seg(q, z, k, 0.0, hi, a, 0.0, lam)
        if tw > t: return 0.0, -1, 0.0
    a0, b0 = lo, hi
    x = 0.5 * (a0 + b0)
    for _ in range(200):
        t = _seg(q, z, k, lo, x, a, 0.0, lam)[0] if sg > 0 else _seg(q, z, k, x, hi, a, 0.0, lam)[0]
        f = t - tw
        if (f > 0) == (sg > 0): b0 = x
        else: a0 = x
        Qx = q[0] + x * x * (q[2] + x * (q[3] + x * q[4]))
        y = x - sg * f * math.sqrt(max(Qx, 0.0))
        if not (a0 < y < b0): y = 0.5 * (a0 + b0)
        if abs(y - x) < 1e-13: x = y; break
        x = y
    return x, sg, 0.0


@njit(cache=True)
def plane(r0, th0, a, Q, s, nmax, H):
    """Crossings of the spin equator: rows (r, phi). Returns the number of crossings before the end."""
    lam, eta, w = constants(r0, th0, a, Q, s); n = 0
    if eta <= 0: return 0, lam, w
    if abs(lam) < 1e-13: lam = 1e-13
    q, z = quartic(lam, eta, a, Q); u0 = 1 / r0; it = -1; outward = s[0] > 0; pt = zdot(r0, th0, a, s, w); z0 = math.cos(th0) if abs(math.cos(th0)) > 1e-12 else 0.0
    for j in range(len(z)):
        x = z[j].real
        if abs(z[j].imag) < 1e-12 * abs(x) and x >= u0 * (1 - 1e-11) and (it < 0 or x < z[it].real): it = j
    B = a * a + eta + lam * lam; w1 = 2 * lam * lam / (B + math.sqrt(max(B * B - 4 * a * a * lam * lam, 0.0))); vp = 1 - w1; G = eta / vp; m = -a * a * vp / G
    c0 = math.atan2(z0 / math.sqrt(vp), pt / math.sqrt(vp * G * (1 - m * min(z0 * z0 / vp, 1.0))))
    f0, _ = F_Pi(c0, m, w1); K = rf(0.0, 1 - m, 1.0); j = math.floor(f0 / (2 * K) + 1e-12) + 1
    while n < nmax:
        t = (2 * K * j - f0) / math.sqrt(G); j += 1
        u, sg, _ = _u_at(q, z, a, Q, lam, u0, outward, it, t)
        if u <= 0: break
        if sg > 0 or outward: _, p = _seg(q, z, it if (outward or (it >= 0 and z[it].real < 1 / (1 + math.sqrt(1 - a * a - Q * Q)))) else -1, min(u, u0), max(u, u0), a, Q, lam)
        else:
            ut = z[it].real; p = _seg(q, z, it, u0, ut, a, Q, lam)[1] + _seg(q, z, it, u, ut, a, Q, lam)[1]
        _, g = polar(t, math.cos(th0), pt, lam, eta, a)
        H[n, 0] = 1 / u; H[n, 1] = -(g + p); n += 1
    return n, lam, w


@njit(parallel=True, cache=True)
def _planes(r0, th0, a, Q, S, nmax):
    n = S.shape[0]; H = np.full((n, nmax, 2), np.nan); c = np.empty(n, np.int64); lam = np.empty(n); w = np.empty(n)
    for i in prange(n): c[i], lam[i], w[i] = plane(r0, th0, a, Q, S[i], nmax, H[i])
    return c, H, lam, w


def planes(r0, th0, d, a=0.0, Q=0.0, nmax=4):
    d = np.asarray(d, float); S = np.ascontiguousarray(d.reshape(-1, 3) @ frame(th0).T)
    c, H, lam, w = _planes(float(r0), float(th0), float(a), float(Q), S, nmax)
    q = d.shape[:-1]; return c.reshape(q), H.reshape(q + (nmax, 2)), lam.reshape(q), w.reshape(q)


# ---- Schwarzschild, closed form ------------------------------------------------------------------
def _roots(b):
    """Roots of 1/b^2 - u^2 + 2u^3 (Darwin): u = 1/6 + cos(t + 2 pi k/3)/3, sin(3t/2) = sqrt27/b."""
    t = 2 / 3 * np.arcsin(np.sqrt(27) / np.asarray(b, complex))
    return [1 / 6 + np.cos(t + 2 * np.pi * k / 3) / 3 for k in (0, 1, 2)]


def _arc(b, x, y, zs):
    """int_y^x du/sqrt(1/b^2 - u^2 + 2u^3) by Carlson's R_F."""
    X = [np.sqrt(2 ** (1 / 3) * (x - z) + 0j) for z in zs]; Y = [np.sqrt(2 ** (1 / 3) * (y - z) + 0j) for z in zs]
    U = [(X[i] * X[j] * Y[k] + Y[i] * Y[j] * X[k]) / (x - y) for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0))]
    return np.abs(2 * elliprf(U[0] ** 2, U[1] ** 2, U[2] ** 2))


def sweep(b, r0, inward, r1=np.inf):
    """Angle swept about the hole from r0 to r1 (default infinity), going in first or not. nan if captured."""
    b, r0 = np.broadcast_arrays(np.asarray(b, float), np.asarray(r0, float)); zs = _roots(b); u0 = 1 / r0; u1 = 1 / r1
    if not inward: return _arc(b, u0, u1, zs)
    ut = np.sort(np.stack([z.real for z in zs]), 0)[1]      # middle root: the turning point
    zs = [np.where(b > np.sqrt(27), z.real, z) for z in zs]
    o = _arc(b, ut, u1, zs) + _arc(b, ut, u0, zs)
    return np.where((b > np.sqrt(27)) & (r0 > 3), o, np.nan)


def impact(r0, psi):
    """b of a static viewer looking at angle psi from the hole's centre."""
    return r0 * np.sin(psi) / np.sqrt(1 - 2 / r0)


def shadow_static(r0):
    """Angular radius of the shadow (Synge 1966), measured from the hole's centre."""
    s = np.arcsin(np.minimum(np.sqrt(27 * (1 - 2 / r0)) / r0, 1)); return s if r0 >= 3 else np.pi - s


def ring_angles(r0, rs, orders=(1, 2, 3)):
    """Einstein rings: psi at which light from a point at areal radius rs exactly behind arrives.
    Order n: the ray sweeps (2n - 1) pi. Solved on the closed form."""
    from scipy.optimize import brentq
    lo = shadow_static(r0); o = []
    for n in orders:
        f = lambda e: float(sweep(impact(r0, lo + math.exp(e)), r0, True, rs)) - (2 * n - 1) * np.pi
        o.append(lo + math.exp(brentq(f, -30, math.log((np.pi / 2 - 1e-4 if r0 < 20 else 1.0) - lo), xtol=1e-14)))
    return np.array(o)


def bend_series(b):
    """4/b + 15 pi/4b^2 + 128/3b^3 + 3465 pi/64 b^4 (Keeton & Petters 2005): far from the hole only."""
    return 4 / b + 15 * np.pi / 4 / b ** 2 + 128 / 3 / b ** 3 + 3465 * np.pi / 64 / b ** 4


# ---- shadow edge of a spinning or charged hole, any viewer distance --------------------------------
def shadow_edge(r0, th0, a, Q=0.0, n=4000):
    """Closed curve of view directions (radial, theta, phi) of the zero-angular-momentum viewer, from the
    spherical photon orbits (Bardeen 1973; Grenzebach, Perlick & Laemmerzahl 2014). a = 0 is a circle."""
    if a == 0:
        rp = (3 + math.sqrt(9 - 8 * Q * Q)) / 2; f = lambda r: 1 - 2 / r + Q * Q / r ** 2
        s = math.asin(min(rp / math.sqrt(f(rp)) * math.sqrt(f(r0)) / r0, 1)); s = s if r0 >= rp else math.pi - s
        t = np.linspace(0, 2 * np.pi, n); return np.stack([-np.cos(s) * np.ones(n), np.sin(s) * np.sin(t), np.sin(s) * np.cos(t)], 1)
    if math.sin(th0) < 1e-3:                                                           # on the axis: lambda = 0, a circle
        from scipy.optimize import brentq
        D = lambda r: r * r - 2 * r + a * a + Q * Q
        r = brentq(lambda r: r * r + a * a - 4 * r * D(r) / (2 * r - 2), 1.5, 3.2, xtol=1e-15); k = 16 * r * r * D(r) / (2 * r - 2) ** 2
        al, _, _, rS, _ = zamo(r0, 0.0, a, Q); s = math.asin(min(math.sqrt(k) * al / rS, 1.0)); s = s if r0 >= r else math.pi - s
        t = np.linspace(0, 2 * np.pi, n); return np.stack([-np.cos(s) * np.ones(n), np.sin(s) * np.sin(t), np.sin(s) * np.cos(t)], 1)
    rh = 1 + math.sqrt(1 - a * a - Q * Q)
    r = 1 + (4.5 - 1) * np.linspace(0, 1, 400001)[1:]; r = r[r > rh]
    D = r * r - 2 * r + a * a + Q * Q; dD = 2 * r - 2
    lam = (r * r + a * a - 4 * r * D / dD) / a; k = 16 * r * r * D / dD ** 2          # double root of R
    eta = k - (lam - a) ** 2; c, s = math.cos(th0), math.sin(th0)
    Th = eta + a * a * c * c - (lam * c / s) ** 2
    ok = np.nonzero(Th >= 0)[0]; i0, i1 = ok[0], ok[-1]
    x = 0.5 * (1 - np.cos(np.linspace(0, np.pi, n)))                                   # dense at the ends
    rr = np.interp(x, [0, 1], [r[i0], r[i1]])
    f = lambda y: np.interp(rr, r, y)
    al, om, gp, rS, rD = zamo(r0, th0, a, Q); lm, TT = f(lam), np.maximum(f(Th), 0)
    w = (1 - om * lm) / al; sp = -lm / (gp * w); st = np.sqrt(TT) / (rS * w)
    sr = -np.sign(r0 - rr) * np.sqrt(np.maximum(1 - sp ** 2 - st ** 2, 0))
    up = np.stack([sr, -st, sp], 1); dn = np.stack([sr, st, sp], 1)[::-1]
    return np.concatenate([up, dn])


# ---- a camera that moves --------------------------------------------------------------------------
def aberrate(s, v):
    """View directions of a camera moving with velocity v (units of c, in the frame at rest) -> the same
    rays' view directions in the frame at rest, and nu_moving/nu_rest. Special relativity, exact."""
    s = np.asarray(s, float); v = np.asarray(v, float); v2 = v @ v
    if v2 == 0: return s, np.ones(s.shape[:-1])
    g = 1 / math.sqrt(1 - v2); vs = s @ v
    # photon travels along -s: p' = (1, -s). Boost by +v into the rest frame
    e = g * (1 - vs); p = -s + ((g - 1) / v2 * (-vs) + g)[..., None] * v
    return -p / e[..., None], 1 / e


def fall_sky(r0, d):
    """Viewer in free fall from rest at infinity at areal r0 (inside the horizon too), Schwarzschild only.
    d: Cartesian view directions, hole centre at -x. Painleve-Gullstrand: E = w (1 + v s_r), L = w r s_t."""
    s = np.asarray(d, float); v = math.sqrt(2 / r0); sr = s[..., 0]; st = np.hypot(s[..., 1], s[..., 2])
    E = 1 + v * sr; b = np.maximum(r0 * st / np.maximum(np.abs(E), 1e-300), 1e-9); outw = sr + v > 0
    ang = np.full(sr.shape, np.nan); bc = math.sqrt(27)
    m = outw & (E > 0) & ((b < bc) | (r0 > 3)); ang[m] = sweep(b[m], r0, False)
    if r0 > 3:
        m = ~outw & (b > bc); ang[m] = sweep(b[m], r0, True)
    e = s[..., 1:] / np.maximum(st, 1e-300)[..., None]; k = np.isfinite(ang); A = np.where(k, ang, 0)
    return np.where(k, 0, 1), np.concatenate([np.cos(A)[..., None], np.sin(A)[..., None] * e], -1), 1 / np.maximum(E, 1e-9)
