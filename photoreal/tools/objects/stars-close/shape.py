"""One surface solver for every star shape: single rotators, tidally stretched stars, contact binaries.

The surface is an equipotential of the Roche potential. A sphere is the case omega = 0, q = 0.
Exact: the point-mass Roche potential and its gradient. Approximate: gravity darkening in binaries (T ~ g^beta).
"""
import numpy as np
from core import unit


class Roche:
    """Lengths in units of the star's mean radius R. For a binary, the companion of mass ratio q = m2/m1 is on +x
    at separation a. omega2 is Omega^2 R^3 / (G m1). The spin axis is z."""

    def __init__(self, omega2=0.0, q=0.0, a=1e9, level=None, both=False):
        self.o2, self.q, self.a, self.both = omega2, q, a, both
        self.xc = a * q / (1 + q) if q else 0.0
        self.level = level if level is not None else self._level_for_unit_volume()

    def pot(self, p):
        r = np.maximum(np.linalg.norm(p, axis=-1), 1e-6)
        out = 1 / r + 0.5 * self.o2 * ((p[..., 0] - self.xc)**2 - self.xc**2 + p[..., 1]**2)
        if self.q:
            d = p - np.array([self.a, 0, 0])
            out = out + self.q * (1 / np.maximum(np.linalg.norm(d, axis=-1), 1e-6) - 1 / self.a)
        return out

    def grad(self, p):
        """Effective gravity vector, units G m1 / R^2 (points inward at the surface)."""
        r = np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1e-6)
        g = -p / r**3 + self.o2 * (p - np.array([self.xc, 0, 0])) * np.array([1, 1, 0])
        if self.q:
            d = p - np.array([self.a, 0, 0])
            g = g - self.q * d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6)**3
        return g

    def radius(self, n, level=None):
        """Distance from the centre to the surface along unit vectors n (one star only)."""
        lev = self.level if level is None else level
        lo, hi = np.full(n.shape[:-1], 0.05), np.full(n.shape[:-1], 1.7 if not self.q else min(1.7, 0.98 * self.a))
        if self.q:
            hi = np.minimum(hi, self._saddle(n))
        elif self.o2:  # the potential along a ray has its minimum where gravity and rotation balance
            hi = np.minimum(hi, (self.o2 * np.maximum(1 - n[..., 2]**2, 1e-12))**(-1 / 3))
        for _ in range(45):
            m = 0.5 * (lo + hi)
            above = self.pot(n * m[..., None]) > lev
            lo = np.where(above, m, lo); hi = np.where(above, hi, m)
        return 0.5 * (lo + hi)

    def _saddle(self, n):
        """Keep the bracket inside the first minimum of the potential along each ray."""
        t = np.linspace(0.05, min(1.7, 0.98 * self.a), 120)
        v = self.pot(n[..., None, :] * t[:, None])
        k = np.argmax(np.diff(v, axis=-1) > 0, axis=-1)
        rising = np.any(np.diff(v, axis=-1) > 0, axis=-1)
        return np.where(rising, t[k], t[-1])

    def _level_for_unit_volume(self):
        n, w = sphere(24, 48)
        lo, hi = 0.6, 4.0
        for _ in range(40):
            m = 0.5 * (lo + hi)
            v = np.sum(w * self.radius(n, m)**3) / (4 * np.pi)
            lo, hi = (m, hi) if v > 1 else (lo, m)
        return 0.5 * (lo + hi)

    def sphere(self):
        return self.o2 == 0 and self.q == 0

    def hit(self, o, d, reach=None):
        """First crossing of rays o + t d with the surface; t is inf on a miss. d is unit length."""
        if self.sphere():
            b = np.sum(o * d, -1); c = np.sum(o * o, -1) - 1.0
            # Stable root for far cameras: closest approach first, then the half chord.
            perp = o - b[..., None] * d
            h2 = 1 - np.sum(perp * perp, -1)
            s = np.sqrt(np.maximum(h2, 0))
            t = np.where(-b - s > 0, -b - s, -b + s)
            return np.where((h2 > 0) & (t > 0), t, np.inf)
        c = np.array([self.a / 2 if self.both else 0, 0, 0]); rad = (self.a / 2 + 1.7) if self.both else 1.7
        oc = o - c; b = np.sum(oc * d, -1)
        h2 = rad**2 - np.sum((oc - b[..., None] * d)**2, -1)
        s = np.sqrt(np.maximum(h2, 0)); t0 = np.maximum(-b - s, 0); t1 = -b + s
        n = 160
        f = lambda t: self.pot(o + t[..., None] * d) - self.level
        out = np.full(b.shape, np.inf); prev = t0
        inside = lambda t: (f(t) > 0) & self._own(o + t[..., None] * d)
        for k in range(1, n + 1):
            t = t0 + (t1 - t0) * k / n
            new = inside(t) & ~np.isfinite(out) & (h2 > 0)
            if np.any(new):
                lo, hi = prev[new], t[new]; oo, dd = np.broadcast_to(o, d.shape)[new], d[new]
                for _ in range(24):
                    m = 0.5 * (lo + hi); q = (self.pot(oo + m[..., None] * dd) > self.level)
                    lo = np.where(q, lo, m); hi = np.where(q, m, hi)
                out[new] = hi
            prev = t
        return out

    def _own(self, p):
        if self.both:
            return np.linalg.norm(p - np.array([self.xc, 0, 0]), axis=-1) < self.edge
        # Beyond the co-rotation radius the potential rises again; exclude it and the companion.
        near = np.linalg.norm(p, axis=-1) < (self._l1() if self.q else min(1.6, self.o2**(-1 / 3)))
        return near

    def _l1(self):
        x = np.linspace(0.05, 0.97, 2000) * self.a
        p = np.zeros((2000, 3)); p[:, 0] = x
        return x[np.argmin(self.pot(p))]

    def normal(self, p):
        return unit(p) if self.sphere() else unit(-self.grad(p))


def sphere(nt, nf):
    """Gauss-Legendre directions and solid-angle weights over the sphere."""
    x, w = np.polynomial.legendre.leggauss(nt)
    ph = (np.arange(nf) + 0.5) * 2 * np.pi / nf
    s = np.sqrt(1 - x * x)
    n = np.stack([np.outer(s, np.cos(ph)), np.outer(s, np.sin(ph)), np.outer(x, np.ones(nf))], -1)
    return n, np.outer(w, np.full(nf, 2 * np.pi / nf))


def rotating(omega):
    """omega is Omega / Omega_Kepler at the actual equator. Returns a Roche shape of unit mean radius."""
    if omega < 0.02:
        return Roche(0.0, level=1.0)
    s = Roche(omega**2, level=1 + 0.5 * omega**2)      # equatorial radius 1
    n, w = sphere(48, 4)
    k = (np.sum(w * s.radius(n)**3) / (4 * np.pi))**(1 / 3)
    out = Roche(omega**2 * k**3, level=(1 + 0.5 * omega**2) * k)
    out.omega, out.req = omega, 1 / k
    return out


def binary_star(q, a_over_r1, omega_sync=True):
    """A tidally stretched star of unit mean radius with a companion of q times its mass at a_over_r1 radii."""
    return Roche((1 + q) / a_over_r1**3 if omega_sync else 0.0, q, a_over_r1)


def contact(q, fill):
    """A contact binary, separation 1, more massive star at the origin. fill runs from the inner (0) to the outer (1)
    critical surface."""
    s = Roche(1 + q, q, 1.0, level=1.0, both=True)
    def saddle(lo, hi):
        x = np.linspace(lo, hi, 4000); p = np.zeros((4000, 3)); p[:, 0] = x
        v = s.pot(p)
        return np.min(v), abs(x[np.argmin(v)] - s.xc)
    inner, _ = saddle(0.1, 0.9); outer, r2 = saddle(1.1, 2.2); _, r3 = saddle(-1.6, -0.3)
    s.edge = min(r2, r3)          # outside this the potential rises again
    s.level = inner + (outer - inner) * fill
    return s


def elr_flux(shape, p):
    """Radiative flux over the surface of a fast rotator, relative to its mean, times nothing else:
    F = g_eff (tan V / tan th)^2 L / (4 pi G M). Espinosa Lara & Rieutord 2011. Unnormalised."""
    r = np.linalg.norm(p, axis=-1); ct = np.clip(np.abs(p[..., 2]) / r, 0, 1); st = np.sqrt(np.maximum(1 - ct**2, 0))
    x = r / shape.req; w2 = shape.omega**2
    th = np.arccos(ct)
    lt = lambda v: np.cos(v) + np.log(np.maximum(np.tan(v / 2), 1e-300))
    tau = w2 * x**3 * ct**3 / 3 + lt(np.clip(th, 1e-9, np.pi / 2))
    lo, hi = np.full(th.shape, 1e-9), np.full(th.shape, np.pi / 2)
    for _ in range(50):
        m = 0.5 * (lo + hi); up = lt(m) < tau
        lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    v = 0.5 * (lo + hi)
    ratio = (np.tan(v) / np.maximum(np.tan(th), 1e-12))**2
    ratio = np.where(th < 2e-3, np.exp(2 * w2 * x**3 / 3), ratio)
    ratio = np.where(th > np.pi / 2 - 4e-3, (1 - w2 * x**3)**(-2 / 3), ratio)
    return np.linalg.norm(shape.grad(p), axis=-1) * ratio


def roche_lobe(q):
    """Eggleton 1983: lobe radius over separation for the star with mass q times the other's."""
    return 0.49 * q**(2 / 3) / (0.6 * q**(2 / 3) + np.log1p(q**(1 / 3)))
