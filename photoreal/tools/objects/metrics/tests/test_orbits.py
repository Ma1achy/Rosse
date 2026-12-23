"""Horizons, light rings, innermost orbits and gas against closed forms and published relations."""
import math, unittest
import numpy as np
from tests import path
import spacetimes as S, orbits as O


class Orbits(unittest.TestCase):
    def near(self, a, b, t=1e-6): self.assertLess(abs(a - b), t, (a, b))

    def test_kerr(self):
        for a in (0., .5, .9, .998):
            m = S.kerr(a); z1 = 1 + np.cbrt(1 - a * a) * (np.cbrt(1 + a) + np.cbrt(1 - a)); z2 = math.sqrt(3 * a * a + z1 * z1)
            for s in (1, -1):
                self.near(O.isco(m, s), 3 + z2 - s * math.sqrt((3 - z1) * (3 + z1 + 2 * z2)), 2e-5)
                self.near(O.light_rings(m, s)[0], 2 * (1 + math.cos(2 / 3 * math.acos(-s * a))))
            self.near(m.horizons()[0], 1 + math.sqrt(1 - a * a)); r = 7.; w, ut, E, L = O.circular(m, r)
            self.near(w, 1 / (r**1.5 + a), 1e-12); self.near(E, (1 - 2 / r + a * r**-1.5) / math.sqrt(1 - 3 / r + 2 * a * r**-1.5), 1e-12)

    def test_charged(self):
        for Q in (.3, .8, 1.): self.near(O.light_rings(S.pd_record(1, Q=Q))[0], 1.5 * (1 + math.sqrt(1 - 8 * Q * Q / 9)))
        self.near(O.isco(S.pd_record(1, Q=1.)), 4., 1e-4)                                # extremal charge
        m = S.pd_record(1, Q=1.); self.near(O.critical_impact(m, 2.), 4., 1e-9)

    def test_naked_charge(self):  # two light rings for 1 < Q^2 <= 9/8, none beyond
        self.assertEqual(len(O.light_rings(S.pd_record(1, Q=1.05))), 2); self.assertEqual(O.light_rings(S.pd_record(1, Q=1.07)), [])

    def test_kottler(self):  # the light ring ignores the cosmological constant
        m = S.pd_record(1, Lam=1e-3); self.near(O.light_rings(m)[0], 3.); self.near(O.critical_impact(m, 3.), 1 / math.sqrt(1 / 27 - 1e-3 / 3), 1e-9)

    def test_regular(self):
        self.assertEqual(len(S.bardeen(.76).horizons()), 2); self.assertEqual(S.bardeen(.78).horizons(), [])  # limit 4/sqrt(27)
        self.assertEqual(len(S.hayward(.76).horizons()), 2); self.assertEqual(S.hayward(.78).horizons(), [])

    def test_sen(self):  # a = 0 is the dilaton hole: closed forms with b = Q^2/2, areal radius^2 = r^2 + 2 b r
        Q = 1.; m = S.kerr_sen(0., Q); b = Q * Q / 2; self.near(m.horizons()[0], 2 - 2 * b)
        r = O.light_rings(m)[0]; f = lambda r: (1 - 2 / (r + 2 * b)) / (r * (r + 2 * b)); self.near(f(r + 1e-4) - f(r - 1e-4), 0, 1e-10)

    def test_jnw(self):
        self.near(O.light_rings(S.jnw(.8))[0], 2 / .8 * (1 + 2 * .8) / 2); self.assertEqual(O.light_rings(S.jnw(.45)), [])

    def test_johannsen_psaltis_light_ring(self): self.near(O.light_rings(S.johannsen_psaltis(0, .05))[0], 3 - .05 / 18, 2e-5)

    def test_melvin(self):  # light rings at 3B^2r^3 - 5B^2r^2 - 4r + 12 = 0 (derived), gone above B = 0.189
        for r in O.light_rings(S.melvin(.05)): b = .05**2; self.near(3 * b * r**3 - 5 * b * r * r - 4 * r + 12, 0, 1e-4)
        self.assertEqual(len(O.light_rings(S.melvin(.18))), 2); self.assertEqual(O.light_rings(S.melvin(.2)), [])

    def test_disc_efficiency_and_plunge(self):
        r, w, ut, F, E, L = O.disc_table(S.kerr(.9)); self.near(1 - E[0], .1558, 1e-4); self.near(r[F.argmax()], 3.45, .1)
        for m in (S.kerr(.9), S.kerr(.9).with_chart(-1.)):
            r0 = O.isco(m); _, ut, E, L = O.circular(m, r0); self.near(O.plunge(m, r0, E, L)[0], 0, 1e-3)
            self.assertLess(O.plunge(m, 1.6, E, L)[0], -.01)
        # flux table against the closed Page-Thorne form for no spin
        r, w, ut, F, E, L = O.disc_table(S.schwarzschild()); x = np.sqrt(r); s3, s6 = math.sqrt(3), math.sqrt(6)
        P = 1.5 / (r**2.5 * (r - 3)) * (x - s6 + s3 / 2 * np.log((x + s3) * (s6 - s3) / ((x - s3) * (s6 + s3))))
        self.assertLess(np.abs(F - P).max() / P.max(), 2e-3)


if __name__ == '__main__': unittest.main()
