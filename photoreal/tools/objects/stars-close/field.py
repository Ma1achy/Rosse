"""Procedural magnetic field, divergence-free in closed form, at any time from the seed.

Unit of length: the stellar radius. Unit of field: gauss.
Below the source surface Rss the field is potential: a dipole plus pairs of point sources buried under the surface,
each with its electrostatic image so that the field is exactly radial on Rss. Above Rss it is a Parker spiral.
Exact: div B = 0 everywhere above the surface; curl B = 0 below Rss; continuity of B_r at Rss.
Approximate: real fields carry currents (twist), and the source surface is a convention.
Loops are drawn with the two Euler potentials of one buried pair, exact for that pair alone.
"""
from dataclasses import dataclass
import numpy as np
from core import rand, unit


@dataclass
class Pair:
    plus: np.ndarray      # positions of the two buried poles
    minus: np.ndarray
    q: float              # strength, G R^2. Flux through the surface is 2 pi q (R^2 G).
    age: float            # days since emergence
    life: float
    area: float           # both spots, fraction of the sphere
    lat: float
    peak: float           # G at the spot centre
    uid: int = 0          # fixed at birth: seeds every pattern that belongs to this pair


class Field:
    def __init__(self, dipole, pairs, rss=2.5, omega=2.9e-6, wind=400e5, radius=6.957e10):
        self.m = np.asarray(dipole, float)    # polar field G times R^3 / 2, vector
        self.pairs, self.rss = pairs, rss
        self.omega, self.wind, self.rcm = omega, wind, radius
        q, pos = [], []
        for p in pairs:
            for s, at in ((1, p.plus), (-1, p.minus)):
                q.append(s * p.q); pos.append(at)
        self.q = np.array(q); self.pos = np.array(pos).reshape(-1, 3)
        r0 = np.linalg.norm(self.pos, axis=-1)
        self.iq = -self.q * rss / r0 if len(pairs) else self.q
        self.ipos = self.pos * (rss**2 / r0**2)[:, None] if len(pairs) else self.pos

    def inner(self, p):
        r = np.linalg.norm(p, axis=-1, keepdims=True)
        md = np.sum(p * self.m, -1, keepdims=True)
        # -grad[ m.r (1/r^3 - 1/Rss^3) ]
        b = 3 * md * p / r**5 - self.m * (1 / r**3 - 1 / self.rss**3)
        for q, at in zip(np.concatenate([self.q, self.iq]), np.concatenate([self.pos, self.ipos])):
            d = p - at
            b = b + q * d / np.linalg.norm(d, axis=-1, keepdims=True)**3
        return b

    def __call__(self, p):
        p = np.asarray(p, float)
        r = np.linalg.norm(p, axis=-1)
        out = r > self.rss
        if not np.any(out):
            return self.inner(p)
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        k = self.omega * self.rcm / self.wind
        ang = k * np.maximum(r - self.rss, 0)
        c, s = np.cos(ang), np.sin(ang)
        foot = np.stack([c * x - s * y, s * x + c * y, z], -1) * (self.rss / np.maximum(r, 1e-9))[..., None]
        base = self.inner(np.where(out[..., None], foot * (1 - 1e-12), p))
        n = p / np.maximum(r, 1e-9)[..., None]
        fn = foot / self.rss
        br = np.sum(base * fn, -1) * (self.rss / np.maximum(r, 1e-9))**2
        phi = np.stack([-y, x, 0 * z], -1)                      # r sin(theta) times the unit azimuth
        far = br[..., None] * n - (br * k)[..., None] * phi
        return np.where(out[..., None], far, base)

    def sheet(self, p):
        """B_r on the source surface along the (wound) radial direction of p, over its rms: zero on the streamer belt."""
        r = np.linalg.norm(p, axis=-1)
        if not hasattr(self, 'map'):                       # 128 x 256 map, baked once per time step
            la = (np.arange(128) + 0.5) / 128 * np.pi - np.pi / 2; lo = np.arange(256) * 2 * np.pi / 256
            n = np.stack([np.cos(la)[:, None] * np.cos(lo), np.cos(la)[:, None] * np.sin(lo), np.sin(la)[:, None] + 0 * lo], -1)
            m = np.sum(self.inner(n * self.rss) * n, -1)
            self.map = m / max(np.sqrt(np.average(m**2, weights=np.cos(la)[:, None] + 0 * m)), 1e-9)
        ang = self.omega * self.rcm / self.wind * np.maximum(r - self.rss, 0)
        u = np.remainder((np.arctan2(p[..., 1], p[..., 0]) + ang) / (2 * np.pi), 1) * 256
        v = np.clip((np.arcsin(np.clip(p[..., 2] / r, -1, 1)) / np.pi + 0.5) * 128 - 0.5, 0, 126.9999)
        i, j = v.astype(int), u.astype(int); fv, fu = v - i, u - j; j0, j1 = j % 256, (j + 1) % 256; m = self.map
        return (m[i, j0] * (1 - fu) + m[i, j1] * fu) * (1 - fv) + (m[i + 1, j0] * (1 - fu) + m[i + 1, j1] * fu) * fv

    def trace(self, p, n=400, step=0.02):
        """Follow field lines both ways. Returns True where both ends reach the surface (closed)."""
        closed = np.ones(p.shape[:-1], bool)
        for sign in (1, -1):
            x = p.copy(); alive = np.ones(closed.shape, bool)
            for _ in range(n):
                h = step * np.maximum(np.linalg.norm(x, axis=-1, keepdims=True) - 0.95, 0.15)
                k1 = unit(self.inner(x)); k2 = unit(self.inner(x + 0.5 * sign * h * k1))
                x = np.where(alive[..., None], x + sign * h * k2, x)
                r = np.linalg.norm(x, axis=-1)
                closed &= ~(alive & (r > self.rss)); alive &= (r > 1.0) & (r < self.rss)
        return closed


def euler(pair, p):
    """Euler potentials of one buried pair: B = grad(alpha) x grad(beta) with alpha = q (cos t1 - cos t2) measured from the
    axis through both poles and beta the angle about it. A loop strand is a small patch in (alpha, beta).
    Also returns the apex height scale: distance from the axis midpoint in units of the pole separation."""
    ax = pair.plus - pair.minus; sep = np.linalg.norm(ax); ax = ax / sep
    d1, d2 = p - pair.plus, p - pair.minus
    r1, r2 = np.linalg.norm(d1, axis=-1), np.linalg.norm(d2, axis=-1)
    a = (np.sum(d1 * ax, -1) / r1 - np.sum(d2 * ax, -1) / r2)          # in [-2, 0]: 0 far away, -2 on the axis between
    mid = 0.5 * (pair.plus + pair.minus); up = unit(mid - ax * np.dot(mid, ax)); side = np.cross(ax, up)
    d = p - mid
    b = np.arctan2(np.sum(d * side, -1), np.sum(d * up, -1))
    return a, b, sep


def seed_pairs(seed, time_days, n_mean, lat0, lat_width, rotation, shear, joy=0.56, polarity=1, life=30.0, area_med=2.4e-4,
               peak=3000.0, max_area=0.02, slots=4):
    """Bipoles alive at a time, from hashed birth slots. n_mean is the mean number alive.
    lat0 and lat_width are functions of birth time (days); rotation(lat) is rad/day in the co-rotating frame.
    Areas are log-normal. Everything is a function of (seed, slot, index), so any time can be asked for directly."""
    out = []
    span = 3 * life                                     # no pair outlives this
    first = int(np.floor((time_days - span) / life))
    for s in range(first, first + 5):
        count = n_mean((s + 0.5) * life)                # mean births per life time = mean number alive
        n = int(count * 1.15 + rand(seed, s, 1))
        for i in range(n):
            u = [float(rand(seed, s, i, k + 2)) for k in range(8)]
            born = (s + u[0]) * life
            age = time_days - born
            g = np.sqrt(-2 * np.log(max(u[1], 1e-9))) * np.cos(2 * np.pi * u[2])
            area = min(area_med * np.exp(0.9 * g), max_area)
            this = life * (0.45 + 0.55 * min((area / area_med)**0.5, 3.0))
            if age < 0 or age > this:
                continue
            north = 1 if u[3] < 0.5 else -1
            h = np.sqrt(-2 * np.log(max(u[4], 1e-9))) * np.cos(2 * np.pi * u[5])
            lat = np.clip(lat0(born) + lat_width(born) * h, 0.02, 1.5) * north
            lon = 2 * np.pi * u[6] + rotation(lat) * time_days
            grow = min(age / (0.12 * this), 1.0) * min((this - age) / (0.5 * this), 1.0)
            a = area * max(grow, 0.0)
            if a < 1e-6:
                continue
            # A pole of strength q at depth d gives q/d^2 at the centre and 2 pi q through the surface.
            # The rim of the penumbra is where the vertical field falls to 0.25 of the peak: rho = 1.23 d.
            rho = np.sqrt(4 * np.pi * (a / 2) / np.pi)
            d = min(rho / 1.23, 0.35); q = peak * d * d
            sep = max(3.0 * rho, 0.02) * (0.7 + 0.8 * u[7]) * (0.6 + 0.4 * min(age / (0.3 * this), 1))
            tilt = joy * np.sin(abs(lat)) * north + 0.25 * (h if abs(h) < 1.5 else 0)
            e = np.array([-np.sin(lon), np.cos(lon), 0]); up = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
            nn = np.cross(up, e)
            lead = e * np.cos(tilt) - nn * np.sin(tilt)
            sgn = polarity * north * (1 if np.floor(born / getattr(lat0, 'cycle', 1e12)) % 2 == 0 else -1)
            A, B = unit(up + lead * sep / 2) * (1 - d), unit(up - lead * sep / 2) * (1 - d)
            out.append(Pair(A if sgn > 0 else B, B if sgn > 0 else A, q, age, this, a, lat, peak, int(rand(seed, s, i, 40) * 1e6)))
    return out
