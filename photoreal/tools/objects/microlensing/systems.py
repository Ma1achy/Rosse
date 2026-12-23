"""What one lens of the crowd is made of: companion star, bound planets, orbits. All from the lens's own id.
Laws: separations log-normal (40 au, 1.5 dex Sun-like; 25 au, 1.3 dex below 0.5 Msun) from star-planet-formation.md;
planets per star beyond the snow line dN/dlogq dlog s = 0.61 (q/1.7e-4)^p s^0.49, p = -0.93 above and 0.6 below (PRIOR, Suzuki 2016)."""
import numpy as np
from finder import unit, fold
import multi
from units import *


def planet_count(qlo=1e-6, qhi=.03, slo=.3, shi=5.):
    a = np.linspace(np.log10(qlo), np.log10(qhi), 600); f = .61 * np.where(a > np.log10(1.7e-4), (10**a / 1.7e-4)**-.93, (10**a / 1.7e-4)**.6)
    da = a[1] - a[0]; s = (shi**.49 - slo**.49) / (.49 * np.log(10)); return a, f, f.sum() * da * s


class System:
    """Lens bodies of one star at any time t (days): offsets in AU on the sky from the centre of mass, and masses."""
    def __init__(self, ident, m, q, re_au, star=True):
        k = fold(ident & 0xffffffff, ident >> 32, 11); self.m = m; self.body = []; self.re = re_au
        u = [unit(k, i, 0, 0) for i in range(12)]; m1 = m / (1 + q)
        if q > 0:
            g = np.sqrt(-2 * np.log(u[0][0])) * np.cos(2 * np.pi * u[0][1]); a = 10**(np.log10(40 if m1 > .5 else 25) + (1.5 if m1 > .5 else 1.3) * g)
            self.body.append((q / (1 + q), max(a, .02), u[1]))
        elif star:
            a, f, n = planet_count(); c = np.cumsum(f) / f.sum(); cnt = int(np.searchsorted(np.cumsum(np.exp(-n) * np.cumprod(np.r_[1., n / np.arange(1, 12)])), u[2][0]))
            for i in range(min(cnt, 3)):
                v = u[3 + 2 * i]; qp = 10**np.interp(v[0], c, a); s = (.3**.49 + v[1] * (5**.49 - .3**.49))**(1 / .49)
                self.body.append((qp, s * re_au * 1.15, u[4 + 2 * i]))       # 1.15: projected to true separation, median

    def at(self, t):
        """(z, e): complex offsets in Einstein radii, shape (len(t), n), and mass fractions. Planets do not add mass."""
        t = np.atleast_1d(np.asarray(t, float)); z = [np.zeros(len(t), complex)]; e = [1.]
        for f, a, v in self.body:
            p = a**1.5 / np.sqrt(self.m) * YR; w = multi.orbit(t, a / self.re, p, np.arccos(2 * v[0] - 1), 2 * np.pi * v[1], 2 * np.pi * v[2], ecc=.3 * v[3])
            z.append(w); e.append(f)
        e = np.array(e); e[0] = 1 - e[1:].sum(); z = np.stack(z, -1); return z - (z * e).sum(-1, keepdims=True), e

    def simple(self):
        """True if one point lens is good to 1 per cent for u > 0.05: bodies all much closer or much wider than the ring."""
        return all(((s := a / self.re) < .07 or s > 8 * max(np.sqrt(f), .1) + 6) for f, a, _ in self.body)
