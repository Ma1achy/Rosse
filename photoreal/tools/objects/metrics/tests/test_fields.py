"""The line elements themselves: do they solve the field equations they claim to?"""
import unittest
import numpy as np
from tests import path
import spacetimes as S, curvature as C

X = np.array([0, 3.1, 2.2, 1.9]) * 1.6


class Fields(unittest.TestCase):
    def test_vacuum(self):
        for m in (S.minkowski(), S.schwarzschild(), S.kerr(.9), S.kerr(.9).with_chart(-1), S.kerr(.9).with_chart(0), S.kerr(1.05).with_sheet(.5),
                  S.pd_record(1, .6, l=.5), S.pd_record(1, 0, l=.5), S.pd_record(1, 0, acc=.03), S.pd_record(1, .7, acc=.03),
                  S.pd_record(1, .7, l=.4, acc=.03), S.kerr_schild(.9), S.weak([[0, 0, 0, 1.]])):
            self.assertLess(C.is_einstein(m, X), 1e-10, m.name)

    def test_cosmological_constant(self):
        for m in (S.pd_record(1, .7, Lam=.02), S.pd_record(1, .6, l=.5, Lam=.02), S.pd_record(1, .7, l=.4, acc=.03, Lam=.02)):
            self.assertLess(C.is_einstein(m, X, .02), 1e-10)

    def test_electrovacuum(self):  # Rainich conditions, needs no knowledge of the field itself
        for m, L in ((S.pd_record(1, Q=.7), 0), (S.pd_record(1, .6, .7), 0), (S.pd_record(1, .6, .7, l=.3, acc=.03, Lam=.02), .02),
                     (S.pd_record(1, 0, .7, acc=.03), 0), (S.melvin(.1), 0), (S.majumdar_papapetrou([[1, 0, 0, .5], [-1, .3, 0, .5]]), 0)):
            t, q, size = C.rainich(m, X, L); self.assertLess(t, 1e-10); self.assertLess(q, 1e-6); self.assertGreater(size, 1e-5)

    def test_matter(self):
        e = np.sort_complex(np.linalg.eigvals(C.ricci(S.jnw(.6), X))); self.assertLess(np.abs(e[:3]).max(), 1e-10)  # scalar: only R_rr
        R = C.ricci(S.halo_hole(10, 100), X); G = R - np.trace(R) / 2 * np.eye(4); n = np.append(0, X[1:] / np.linalg.norm(X[1:]))
        self.assertLess(abs(n @ G @ n), 1e-10)  # no radial pressure: matter on circular orbits
        self.assertGreater(abs(np.trace(R)), 1e-5)
        R = C.ricci(S.vaidya(1, 1.5, 6, 3), X); self.assertLess(abs(np.trace(R)), 1e-10); self.assertLess(np.abs(R @ R).max(), 1e-10)  # null dust
        self.assertGreater(np.abs(R).max(), 1e-3)

    def test_quasi_kerr_is_first_order(self):
        a, b = (C.is_einstein(S.quasi_kerr(0, e), X) for e in (.02, .04)); self.assertAlmostEqual(b / a, 4, delta=.05)

    def test_binary_error_falls_with_separation(self):
        """Superposed holes are not a solution. Record the size of the failure at the midpoint above the orbit."""
        e = [C.is_einstein(S.binary(d=d), [0, 0, 0, d / 2]) * d**2 for d in (6., 10., 20., 40.)]
        self.assertTrue(all(a > b for a, b in zip(e, e[1:])), e); self.assertLess(e[2], .1)

    def test_one_boosted_hole_is_exact(self):
        self.assertLess(C.is_einstein(S.binary(m2=0., chi1=.7, d=10., m1=1.), [0, 5., 4., 2.]), 1e-8)


if __name__ == '__main__': unittest.main()
