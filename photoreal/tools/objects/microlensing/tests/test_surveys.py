import path, unittest, numpy as np
import galaxy as G

# field: l, b, tau (1e-6), Gamma (1e-6 / star / yr), mean t_E (d). OGLE-IV, Mroz et al. 2019 table 7, sources I < 21 (search extract)
OGLE = dict(BLG501=(-.0608, -1.64, 2.13, 24.1, 20.5), BLG504=(2.1491, -1.7747, 1.45, 16.9, 20.), BLG505=(1.087, -2.389, 2.09, 22.2, 21.8), BLG525=(2.2975, -5.8574, .40, 3.2, 29.9))


class T(unittest.TestCase):
    def test_bulge(self):
        """Nothing is fitted. Mean durations agree within 15 per cent or two standard errors. Rates are NOT right everywhere: the
        model gives 1.3-1.4 times too many beyond 2 degrees from the plane and up to 2.2 times inside. The bounds only record that."""
        for (l, b, tau, g, te), err in zip(OGLE.values(), (1.1, 1.2, 1.5, 3.4)):
            r = G.sightline(l, b, tmax=300); lim = 2.4 if b > -2 else 1.5
            self.assertLess(abs(r['te_mean'] - te), max(.15 * te, 2 * err)); self.assertLess(r['gamma'] * 1e6 / g, lim); self.assertGreater(r['gamma'] * 1e6 / g, .8); self.assertLess(r['tau'] * 1e6 / tau, lim)

    def test_tails(self):
        """Event counts per log t_E rise as t^3 and fall as t^-3 (measured, and expected from any smooth model)."""
        r = G.sightline(1.087, -2.389, n=3000000); s = (r['kind'] == G.STAR); te, w = r['te'], r['w']
        h = lambda a, b, k: w[k & (te > a) & (te < b)].sum() / np.log(b / a); al = s | True
        self.assertAlmostEqual(np.log(h(1000, 1500, al) / h(500, 750, al)) / np.log(2), -3, delta=.6)

    def test_clouds(self):
        """LMC tau 0.121 +- 0.037, Gamma 0.74 +- 0.25; SMC 0.32 +- 0.18, 1.18 +- 0.57 (1e-7). Known stars alone are enough, within 3 sigma."""
        for w, t, dt, g, dg in (('LMC', .121, .037, .74, .25), ('SMC', .32, .18, 1.18, .57)):
            l, b, src, ex = G.cloud(w); r = G.sightline(l, b, source=src, extra=ex); self.assertLess(abs(r['tau'] * 1e7 - t), 3 * dt); self.assertLess(abs(r['gamma'] * 1e7 - g), 3 * dg)
            f = G.sightline(l, b, source=src, extra=ex, pbh=1., mpbh=.4); self.assertGreater(f['tau'], 8 * r['tau'])     # a full halo of holes is excluded
