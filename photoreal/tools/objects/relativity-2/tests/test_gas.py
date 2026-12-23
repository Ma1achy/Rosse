import math, unittest
import numpy as np
from tests.test_hole import H, dirs, lower
import gas as G
class Gas(unittest.TestCase):
    def test_same_rays(self):
        """With no gas, the gas march gives the same sky as hole.look."""
        for a, r in ((0., 7.), (.9, 7.), (.9, 1.1), (0., 1.)):
            g = G.Gas(a, tau=0.); P = H.Path(H.start(30., 1.3, a), a, r); s = P.s[-1]; d = dirs(400); A = H.look(s, d, a, 80); B = G.look(s, d, g, 80); self.assertGreater((A[2] == B[2]).mean(), .995); ok = ~A[2] & ~B[2]; self.assertLess(np.median(np.linalg.norm(A[0] - B[0], axis=1)[ok]), 1e-8); np.testing.assert_allclose(A[1][ok], B[1][ok], rtol=1e-9)
    def test_gas_velocity(self):
        """The gas's 4-velocity rebuilt in Kerr-Schild form has length -1 on both sides of the horizon, and nu = -p.u agrees with the short formula."""
        for a in (0., .9):
            g = G.Gas(a)
            for r in (g.ri * 2, g.ri * .9, H.rplus(a), .8 * H.rplus(a)):
                E, L, A = G.gasmove(r, g.p); s = H.start(r, np.pi / 2, a, E, L); w = A - (E * (r * r + a * a) - a * L); self.assertAlmostEqual(s[1] @ lower(s, a, s[1]), -1, 10)
                for d in dirs(5):
                    p = s[1] - np.einsum('i,ij->j', d, s[2:]); f = H.ks(*s[0, 1:], a); e = H.begin(s, d, a, f[1], f[2], f[5], r); El, Ll, td, rr = e[:4]; K = td**2 + (a * El - Ll)**2; Al = El * (r * r + a * a) - a * Ll - rr
                    if Al > 1e-3 * r * r: self.assertAlmostEqual(((Al * ((a * E - L)**2 + r * r) / A + K / Al * A) / 2 - (Ll - a * El) * (L - a * E)) / r / r, 1., 6)
    def test_gas_light_crosses_the_horizon(self):
        """The picture of the gas does not jump as the camera goes through, with spin or without."""
        for a in (0., .9):
            g = G.Gas(a, tau=.4); rp = H.rplus(a); P = H.Path(H.start(30., 1.2, a), a, .9 * rp); d = dirs(20000); c = [G.look(P.at(P.time_of(rp * k)), d, g, 60, 2e-3)[4][:, 1] for k in (1.002, 1.001, .999, .998)]
            step = lambda x, y: np.abs(x - y).sum() / x.sum(); self.assertLess(step(c[1], c[2]), 3 * max(step(c[0], c[1]), step(c[2], c[3])) + .02, f'spin {a}')
            if a:                                             # light with energy <= 0 far away: from gas dragged round just outside a spinning hole
                s = P.at(P.time_of(rp)); p = s[1] - np.einsum('ni,ij->nj', d, s[2:]); f, l = H.ks(*s[0, 1:], a)[1:3]; neg = p[:, 0] - f * (p @ l) <= 0; self.assertGreater(c[1][neg].sum(), 0); self.assertLess(abs(c[2][neg].sum() / c[1][neg].sum() - 1), .05)

    def test_ring_seen_from_the_pole(self):
        """Light leaving a ring straight up the axis: g = 1/(u^t) = sqrt(1 - 3/r) without spin; with spin 1/u^t = q/(1 + a/r^1.5)."""
        for a in (0., .9):
            g = G.Gas(a); r = 11.; K = 60.; P = r * r + a * a; rr = math.sqrt(P * P - (r * r - 2 * r + a * a) * K); k = (P + rr) / (r * r - 2 * r + a * a)
            self.assertAlmostEqual(1 / G.gasnu(r, 0., rr / r / r, k, 1., a * a, 0., g.p), math.sqrt(1 - 3 / r + 2 * a / r**1.5) / (1 + a / r**1.5), 12)
if __name__ == '__main__': unittest.main()
