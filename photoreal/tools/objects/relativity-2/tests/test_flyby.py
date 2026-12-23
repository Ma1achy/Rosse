import math, unittest
import numpy as np
from tests.test_hole import H, O, dirs
import flyby as P
class Flyby(unittest.TestCase):
    def test_two_ways_agree(self):
        """Flying camera past a still ball = still camera and a flying, shortened ball seen by delayed light: same struck points."""
        for v in (.5, .9, .99):
            b = np.array([0, v, 0]); ga = 1 / math.sqrt(1 - v * v); miss = np.array([3., 0, .4])
            for tau in (-2., 0., 1.5):
                eye = miss + b * tau * ga; c = O.to_ship(O.unit(-eye)[None], b)[0][0]; d = c + .22 / ga * dirs(900); d /= np.linalg.norm(d, axis=1)[:, None]       # around the seen place
                q, _ = O.to_stars(d, b); t = np.array([P._ball(eye, x, 0., 0., 0., 1.) for x in q]); A = eye + t[:, None] * q
                # B: at closest approach (t = 0) the ball's centre is at -miss, moving at -b; camera clock tau
                s, own = P.strike_moving(-miss, -b, tau, d); ok = (t > 0); self.assertGreater(ok.sum(), 10); bad = np.isnan(s) == ok; self.assertLessEqual(bad.sum(), 1); k = ok & ~np.isnan(s); self.assertLess(np.abs(A[k] - own[k]).max(), 2e-5)
    def test_round_outline(self):
        """The outline of the ball stays a circle at any speed: all edge directions make one angle with one axis."""
        eye = np.array([3., -4., .4]); u = O.unit(-eye); h = math.asin(1 / np.linalg.norm(eye)); e1 = O.unit(np.cross(u, [0, 0, 1])); e2 = np.cross(u, e1); p = np.linspace(0, 2 * np.pi, 50); r = math.cos(h) * u + math.sin(h) * (np.cos(p)[:, None] * e1 + np.sin(p)[:, None] * e2)
        for v in (.5, .9, .99): d = O.to_ship(r, np.array([0, v, 0]))[0]; n = np.linalg.svd(d - d.mean(0))[2][2]; self.assertLess(np.ptp(d @ n), 1e-12)
if __name__ == '__main__': unittest.main()
