"""What one lens of the crowd is made of: companion star, bound planets, orbits. All from the lens's own id.
Laws: separations log-normal (40 au, 1.5 dex Sun-like; 25 au, 1.3 dex below 0.5 Msun) from star-planet-formation.md;
planets per star beyond the snow line dN/dlogq dlog s = 0.61 (q/1.7e-4)^p s^0.49, p = -0.93 above and 0.6 below (PRIOR, Suzuki 2016)."""
import numpy as np
from finder import unit, fold, companion, separation
import multi
from units import *


def planet_count(qlo=1e-6, qhi=.03, slo=.3, shi=5.):
    a = np.linspace(np.log10(qlo), np.log10(qhi), 600); f = .61 * np.where(a > np.log10(1.7e-4), (10**a / 1.7e-4)**-.93, (10**a / 1.7e-4)**.6)
    da = a[1] - a[0]; s = (shi**.49 - slo**.49) / (.49 * np.log(10)); return a, f, f.sum() * da * s


class System:
    """Lens bodies of one drawn event at any time t (days): places in units of re_au, axes as Field.path, and mass fractions.
    part: 0 one lens or a close pair (origin at the centre of mass); 1, 2 the first or second star of a wide pair (origin on it)."""
    def __init__(self, ident, m1, q, re_au, part=0, star=True):
        self.id = int(ident) & 0xffffffff; self.m1, self.q, self.part, self.re = m1, q, part, re_au; self.planets = []; k = fold(self.id, 0, 12)
        self.m = m1 * (1 + q); self.own = self.m if part == 0 else m1 if part == 1 else m1 * q; self.a = float(companion(np.int64(self.id), m1)[0]) if q > 0 else 0.
        if star and q == 0:
            u = [unit(k, i, 0, 0) for i in range(8)]; a, f, n = planet_count(); c = np.cumsum(f) / f.sum(); cnt = int(np.searchsorted(np.cumsum(np.exp(-n) * np.cumprod(np.r_[1., n / np.arange(1, 12)])), u[0][0]))
            for i in range(min(cnt, 3)):
                v = u[1 + 2 * i]; self.planets.append((10**np.interp(v[0], c, a), 1.15 * (.3**.49 + v[1] * (5**.49 - .3**.49))**(1 / .49), u[2 + 2 * i]))   # 1.15: projected to true, median

    def at(self, t):
        t = np.atleast_1d(np.asarray(t, float)); z = [np.zeros(len(t), complex)]; e = [1.]
        if self.q > 0:
            w = separation(np.int64(self.id), self.m1, self.m, t) / self.re; f = self.q / (1 + self.q)
            if self.part == 0: return np.stack([-f * w, (1 - f) * w], -1), np.array([1 - f, f])
            z.append(w if self.part == 1 else -w); e.append((self.m - self.own) / self.own)
        for qp, s, v in self.planets:
            a = s * self.re; z.append(multi.orbit(t, s, a**1.5 / np.sqrt(self.own) * YR, np.arccos(2 * v[0] - 1), 2 * np.pi * v[1], 2 * np.pi * v[2], .3 * v[3])); e.append(qp)
        return np.stack(z, -1), np.array(e)

    def simple(self):
        """True if one point lens is good to about 1 per cent for u above 0.05."""
        if self.q > 0: return self.a / self.re < .07 or self.a / self.re > 40
        return not self.planets
