import math, os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'moving-observer'))
import hole as H, observer as O
rng = np.random.default_rng(1)
def dirs(n): v = rng.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1)[:, None]
def lower(s, a, v): r, f, l, *_ = H.ks(*s[0, 1:], a); return np.array([-v[0], *v[1:]]) + f * l * (l @ v)
def consts(s, a): p = lower(s, a, s[1]); return -p[0], s[0, 1] * p[2] - s[0, 2] * p[1]


class Hole(unittest.TestCase):
    def test_metric_slopes(self):
        for a in (0., .9):
            x = np.array([1.3, -.7, .5]); h = 1e-5; _, _, _, df, dl, dr = H.ks(*x, a)
            for i in range(3):
                e = np.eye(3)[i] * h; p, m = H.ks(*(x + e), a), H.ks(*(x - e), a)
                self.assertAlmostEqual(dr[i], (p[0] - m[0]) / 2 / h, 7); self.assertAlmostEqual(df[i], (p[1] - m[1]) / 2 / h, 7); np.testing.assert_allclose(dl[i], (p[2] - m[2]) / 2 / h, atol=1e-7)

    def test_carried_frame(self):
        """Energy, spin momentum, lengths and angles all stay through both kinds of fall WITHOUT being repaired; the clock is the textbook one."""
        P = H.Path(H.start(12., np.pi / 2, 0.), 0., .02, eps=.01, fix=False); self.assertAlmostEqual(P.t[-1], math.sqrt(2) / 3 * (12**1.5 - .02**1.5), 6)
        for a, q in ((0., P), (.9, H.Path(H.start(12., 1.2, .9, 1., .8, thdot=1.), .9, H.rminus(.9) * 1.01, eps=.01, fix=False))):
            s = q.s[-1]; np.testing.assert_allclose(consts(s, a), consts(q.s[0], a), atol=2e-5); G = np.array([[v @ lower(s, a, w) for w in s[1:]] for v in s[1:]]); np.testing.assert_allclose(G, np.diag([-1, 1, 1, 1]), atol=3e-5 if a else 2e-3)

    def test_start_is_asked_for(self):
        for a, E, L in ((0., 1., 0.), (.9, .97, 2.), (.5, 1.1, -1.)): s = H.start(9., 1.1, a, E, L); np.testing.assert_allclose(consts(s, a), (E, L), atol=1e-12)

    def test_outside_matches_first_pass(self):
        """Same sky directions and g as the tested tracer of the first pass, spin and all."""
        import rays as R
        for a in (0., .6, .95):
            r, th = 6., 1.1; s = H.start(r, th, a); st = H.still(s, a); st[2:] = zamo_axes(st, a, r); d = dirs(300); q, g, k, _ = H.look(st, d, a, 300)
            Q, G, K = O.hole_map(d, r, th, a, np.zeros(3), 300); same = k == K; self.assertGreater(same.mean(), .99); ok = ~k & ~K & (g > 0)
            np.testing.assert_allclose(g[ok], G[ok], rtol=1e-9)
            # infalling azimuth equals the usual one far away; the camera's own differs by a known turn
            rp, rm = H.rplus(a), H.rminus(a); tw = -a / (rp - rm) * math.log((r - rp) / (r - rm)) if a else 0.; c, z = math.cos(tw), math.sin(tw); Q = Q @ np.array([[c, z, 0], [-z, c, 0], [0, 0, 1]])
            err = np.linalg.norm(q - Q, axis=1)[ok]; self.assertLess(np.median(err), 1e-6)

    def test_inside_no_spin(self):
        """Fall from far away: straight out g = 1/(1 + sqrt(2/r)) at every depth, and the dark part grows as the closed form says."""
        P = H.Path(H.start(60., np.pi / 2, 0.), 0., .01)
        for r in (30., 6., 2., 1., .3, .05, .011):
            s = P.at(P.time_of(r)); q, g, k, _ = H.look(s, np.array([[1., 0, 0], [0, 1e-9, 1.]]), 0., 200); self.assertAlmostEqual(g[0], 1 / (1 + math.sqrt(2 / r)), 5); np.testing.assert_allclose(q[0], [1, 0, 0], atol=1e-6)
            self.assertAlmostEqual(g[1], 1., 5)                       # sideways: no shift at all, at any depth
            t = np.linspace(0, np.pi, 4001); k = H.look(s, np.stack([np.cos(t), 0 * t, np.sin(t)], -1), 0., 200)[2]; edge = t[np.argmax(k)]; self.assertAlmostEqual(edge, dark_edge(r), delta=2e-3)

    def test_light_through_both_ways(self):
        """Dark rule with spin inside: agrees with following the ray in the un-separated Kerr-Schild form."""
        a = .9; P = H.Path(H.start(20., 1.3, a, 1., .5), a, H.rminus(a) * 1.02); s = P.at(P.time_of(1.0)); d = dirs(120); q, g, k, _ = H.look(s, d, a, 160); n = 0
        for i in range(len(d)):
            Q, dark = slow(s, d[i], a)
            if k[i] == dark: n += 1
            if not dark and not k[i]: self.assertLess(np.linalg.norm(Q - q[i]), 2e-2 if g[i] < 5 else .2)
        self.assertGreaterEqual(n, 118)


def zamo_axes(s, a, r):
    """Radial, theta, phi axes square to s[1]."""
    x, y, z = s[0, 1:]; c = z / r; sn = math.sqrt(1 - c * c); ph = math.atan2(y, x) - math.atan2(a, r); e = np.exp(1j * ph); out = []
    _, f, l, _, _, dr = H.ks(x, y, z, a); w = (r + 1j * a) * e; p = np.array([0, (1j * w * sn).real, (1j * w * sn).imag, 0]); t = np.array([0, (w * c).real, (w * c).imag, -r * sn]); lo = lambda v: lower(s, a, v)
    o = [None] * 3; o[2] = p / math.sqrt(p @ lo(p)); o[1] = t / math.sqrt(t @ lo(t)); rad = np.array([0, *dr]); R = rad.copy()
    for b, sg in ((s[1], -1), (o[1], 1), (o[2], 1)): R = R - sg * (R @ lo(b)) * b
    o[0] = R / math.sqrt(R @ lo(R)); return np.array(o)


def dark_edge(r):
    """No spin, falling from rest far away: angle from straight out to the edge of the dark, from the light orbit b = sqrt 27."""
    b = math.sqrt(27); be = math.sqrt(2 / r); R = math.sqrt(max(1 - (1 - 2 / r) * b * b / r / r, 0)); out = R if r < 3 else -R   # forward light at the edge moves out (r<3) or in
    # forward p^r / E = -R when it falls in. Seen from the falling frame: k_r = (p^r + be*E_local...)/...
    pr = -R if r < 3 else R; E = (1 + be * pr) / (1 - 2 / r) if abs(r - 2) > 1e-9 else None
    if E is None: E = .5 * (b * b / r / r + 1)                 # limit at the horizon, light falling in
    return math.atan2(b / r / E, -(pr + be * E) / E)


def slow(s, d, a):
    """Backward ray by the plain equation of a free path in Kerr-Schild coordinates, tiny steps."""
    y = np.zeros((5, 4)); y[0] = s[0]; y[1] = s[1] - np.einsum('i,ij->j', d, s[2:]); y[2:] = 0; k = np.empty((4, 5, 4)); rp = H.rplus(a)
    for n in range(20000):
        r = H.ks(*y[0, 1:], a)[0]; w = np.abs(y[1]).max(); h = -.02 * r / w
        if w > 3e4 or r > 3e3: break
        H._carry(y, a, k[0]); H._carry(y + h / 2 * k[0], a, k[1]); H._carry(y + h / 2 * k[1], a, k[2]); H._carry(y + h * k[2], a, k[3]); y = y + h / 6 * (k[0] + 2 * k[1] + 2 * k[2] + k[3])
    v = -y[1, 1:]; return v / np.linalg.norm(v), r < 3e3


if __name__ == '__main__': unittest.main()
