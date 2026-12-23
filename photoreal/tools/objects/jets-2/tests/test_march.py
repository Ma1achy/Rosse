"""Light through a slab and a ball against closed forms."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from march import *


class T(unittest.TestCase):
    def test_slab_with_absorption(self):  # I = j/k (1 - exp(-k L))
        v = np.zeros((32, 32, 32, 3), np.float32); v[..., 0] = 2.; v[..., 1] = 1.; v[..., 2] = .1; cam, h = flat([16, 16, 16], [0, 0, 1], [0, 1, 0], 10)
        for c in (False, True): im = render(v, (1., 0.), cam, 8, 8, 4, .25, c, h); self.assertAlmostEqual(float(im[4, 4, 0]) / (20 * (1 - np.exp(-3.2))), 1, delta=.012); self.assertAlmostEqual(float(im[4, 4, 1]) / 32, 1, delta=.012); self.assertAlmostEqual(float(im[4, 4, 2]) / 3.2, 1, delta=.012)

    def test_total_light_same_near_and_far(self):
        g = np.random.default_rng(1); v = np.zeros((32, 32, 32, 2), np.float32); v[10:22, 10:22, 10:22, 0] = g.random((12, 12, 12)); s = []
        for w in (40, 80, 160): cam, h = flat([16, 16, 16], [1, 2, .5], [0, 0, 1], w); im = render(v, (0.,), cam, 160, 160, 2, .4, True, h); s.append(im[..., 0].sum() * (w / 160)**2)
        self.assertLess(max(s) / min(s) - 1, .02); self.assertAlmostEqual(s[0] / v.sum(), 1, delta=.02)

    def test_column(self): r = np.full((24, 24, 24), .5, np.float32); c = column(r, (12, 12, 12), .5); self.assertAlmostEqual(float(c[12, 12, 22]), .5 * np.hypot(10.5, np.hypot(.5, .5)), delta=.05)


if __name__ == '__main__': unittest.main()
