"""Where everything is at any time, with no stepping.

EXACT: the Kepler problem, integer phase, transit geometry (circular discs). APPROXIMATE: slow changes of e, node and tilt come
from Laplace-Lagrange theory (first order in mass, second in e and i); short-period wobbles and librations are left out.
"""
import math
import numpy as np
from core import G, MSUN, AU, YEAR, C

TICK = 1 / 16                       # s. A signed 64-bit count then spans +-18 Gyr.
TWO64 = 1 << 64


def rate_word(period_s):
    """Turns per tick as an unsigned 64-bit fraction. This word, not the float, DEFINES the period."""
    return int(round(TWO64 * TICK / period_s)) % TWO64


def word_period(word):
    return TWO64 * TICK / word


def phase(word0, rate, ticks, frac=0.0):
    """Turns in [0, 1) at an integer tick count: wraps exactly, so there is no loss after 1e13 turns, forwards or back."""
    w = (word0 + rate * ticks) % TWO64
    return (w / TWO64 + rate / TWO64 * frac) % 1.0


def kepler(m, e):
    """Eccentric anomaly from mean anomaly (rad). Markley 1995 starter, then two Halley steps. Below 1e-14 for e < 0.97."""
    m = np.asarray(m, float); e = np.broadcast_to(np.asarray(e, float), m.shape)
    x = (m + np.pi) % (2 * np.pi) - np.pi
    s, y = np.sign(x), np.abs(x)
    al = (3 * np.pi**2 + 1.6 * np.pi * (np.pi - y) / (1 + e)) / (np.pi**2 - 6)
    d = 3 * (1 - e) + al * e
    q = 2 * al * d * (1 - e) - y * y
    r = 3 * al * d * (d - 1 + e) * y + y**3
    w = (np.abs(r) + np.sqrt(q**3 + r * r))**(2 / 3)
    ea = (2 * r * w / (w * w + w * q + q * q) + y) / d
    for _ in range(2):
        f0, f1, f2 = ea - e * np.sin(ea) - y, 1 - e * np.cos(ea), e * np.sin(ea)
        ea = ea - 2 * f0 * f1 / (2 * f1 * f1 - f0 * f2)
    return s * ea


def position(a, e, inc, node, peri, m):
    """Position in the reference plane's axes, units of a. All angles in radians."""
    ea = kepler(m, e)
    x, y = a * (np.cos(ea) - e), a * np.sqrt(1 - e * e) * np.sin(ea)
    cw, sw, cn, sn, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(inc), np.sin(inc)
    u, v = x * cw - y * sw, x * sw + y * cw
    return np.stack([u * cn - v * sn * ci, u * sn + v * cn * ci, v * si], -1)


def mean_from_true(f, e):
    """Closed form, so the time of any alignment is closed form too."""
    ea = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
    return ea - e * np.sin(ea)


def laplace_b(s, j, al):
    """Laplace coefficient by the trapezium rule on a circle, which converges geometrically."""
    n = 256 if al < 0.9 else 1024
    p = np.arange(n) * 2 * np.pi / n
    return 2 * np.mean(np.cos(j * p) / (1 - 2 * al * np.cos(p) + al * al)**s)


class Secular:
    """Eccentricity and inclination vectors of N planets at any time, as sums of N turning vectors."""

    def __init__(self, mstar, m, a, e, inc, node, peri, gr=True):
        """Masses in Msun, a in au, rates in rad/yr. e, inc, node, peri are the values at t = 0."""
        m, a = np.asarray(m, float), np.asarray(a, float)
        n = 2 * np.pi * np.sqrt((mstar + m) / a**3); N = len(m)
        A, B = np.zeros((N, N)), np.zeros((N, N))
        for j in range(N):
            for k in range(N):
                if j == k: continue
                al = min(a[j], a[k]) / max(a[j], a[k]); bar = al if a[k] > a[j] else 1.0
                c = 0.25 * n[j] * m[k] / (mstar + m[j]) * al * bar
                b1, b2 = laplace_b(1.5, 1, al), laplace_b(1.5, 2, al)
                A[j, j] += c * b1; A[j, k] = -c * b2
                B[j, j] -= c * b1; B[j, k] = c * b1
            if gr:
                A[j, j] += 3 * n[j] * (G * mstar * MSUN) / (a[j] * AU * C * C)
        L = np.sqrt(np.maximum(m, 1e-14) * n * a * a)         # makes A and B symmetric to first order in mass
        self.L = L
        S = lambda M: 0.5 * (M * L[:, None] / L[None, :] + (M * L[:, None] / L[None, :]).T)
        self.g, U = np.linalg.eigh(S(A)); self.s, V = np.linalg.eigh(S(B))
        z = L * np.asarray(e) * np.exp(1j * (np.asarray(node) + np.asarray(peri)))
        w = L * np.sin(np.asarray(inc) / 2) * np.exp(1j * np.asarray(node))
        self.U, self.V, self.cz, self.cw = U, V, U.T @ z, V.T @ w

    def at(self, years):
        """e, inc, node, peri at one time."""
        z = self.U @ (self.cz * np.exp(1j * self.g * years)) / self.L
        w = self.V @ (self.cw * np.exp(1j * self.s * years)) / self.L
        node = np.angle(w)
        return np.minimum(np.abs(z), 0.95), 2 * np.arcsin(np.minimum(np.abs(w), 1)), node, np.angle(z) - node

    def e_max(self):
        return np.abs(self.U * self.cz[None, :]).sum(1) / self.L


def disc_overlap(d, r1, r2):
    """Area shared by two discs with centres d apart."""
    if d >= r1 + r2: return 0.0
    if d <= abs(r1 - r2): return math.pi * min(r1, r2)**2
    a = math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1))
    b = math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    return r1 * r1 * (a - math.sin(2 * a) / 2) + r2 * r2 * (b - math.sin(2 * b) / 2)


def covered(d, rs, rp, u1=0.4, u2=0.25, n=24):
    """Fraction of a limb-darkened star's light hidden by a disc of radius rp with its centre d away.
    Gauss-Legendre over star radius of the closed-form arc; two panels, split at the disc's inner edge."""
    if d >= rs + rp: return 0.0
    x, w = np.polynomial.legendre.leggauss(n)
    lo, hi = max(0.0, d - rp), min(rs, d + rp)
    cuts = sorted({lo, min(max(abs(rp - d), lo), hi), 0.5 * (lo + hi), hi})
    tot = 0.0
    if rp > d:                                                  # a full inner circle is covered
        cuts = sorted(set(cuts) | {0.0})
    for a, b in zip(cuts, cuts[1:]):
        # A sine change of variable takes the square-root ends out.
        th = 0.25 * np.pi * (x + 1); r = a + (b - a) * np.sin(th)**2; dr = (b - a) * np.sin(2 * th) * 0.25 * np.pi * w
        c = (r * r + d * d - rp * rp) / np.maximum(2 * r * d, 1e-300)
        arc = 2 * np.arccos(np.clip(c, -1, 1))
        mu = np.sqrt(np.maximum(1 - (r / rs)**2, 0))
        tot += np.sum(arc * r * (1 - u1 * (1 - mu) - u2 * (1 - mu)**2) * dr)
    return tot / (math.pi * rs * rs * (1 - u1 / 3 - u2 / 6))


def sun_visible(p, sun, r_sun, body, r_body):
    """Share of the sun's disc seen from p past a round body: umbra 0, penumbra between, annulus included. Closed form."""
    vs, vb = np.asarray(sun) - p, np.asarray(body) - p
    ds, db = np.linalg.norm(vs), np.linalg.norm(vb)
    if db >= ds or db <= r_body: return 1.0 if db > r_body else 0.0
    a_s, a_b = math.asin(min(r_sun / ds, 1)), math.asin(min(r_body / db, 1))
    sep = math.atan2(np.linalg.norm(np.cross(vs, vb)), float(vs @ vb))
    return 1 - disc_overlap(sep, a_s, a_b) / (math.pi * a_s**2)


def next_conjunction(a, e, inc, node, peri, word0, rate, ticks, toward):
    """First tick after `ticks` when the planet crosses the plane through the star that holds `toward` (unit vector to the
    viewer) on the near side. Closed form for a distant viewer."""
    # In the orbit's own plane the viewer's projection has a fixed true longitude.
    cn, sn, ci, si = math.cos(node), math.sin(node), math.cos(inc), math.sin(inc)
    ex = np.array([cn, sn, 0.0]); ey = np.array([-sn * ci, cn * ci, si])
    f = math.atan2(float(toward @ ey), float(toward @ ex)) - peri
    target = (float(mean_from_true(np.float64(f), e)) / (2 * math.pi)) % 1.0
    ahead = (target - phase(word0, rate, ticks)) % 1.0
    return ticks + int(round(ahead * TWO64 / rate))
