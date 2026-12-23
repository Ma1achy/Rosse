import path, unittest, numpy as np
import galaxy as G, finder as F, single, multi, systems
from units import *

ST = F.star_field(1.087, -2.389, .5, 200000); FD = F.Field()


class T(unittest.TestCase):
    def test_rng(self):
        """Same bits as src/rosse-core/rng.ts (values worked by plain integer arithmetic)."""
        def ref(a, b, c, d):
            m = 0xffffffff; x, y, z, w = [(v * 1664525 + 1013904223) & m for v in (a, b, c, d)]
            for r in range(2):
                x = (x + y * w) & m; y = (y + z * x) & m; z = (z + x * y) & m; w = (w + y * z) & m
                if r == 0: x ^= x >> 16; y ^= y >> 16; z ^= z >> 16; w ^= w >> 16
            return x, y, z, w
        for k in ((1, 2, 3, 4), (4294967295, 7, 0, 99)): self.assertEqual(tuple(int(v) for v in F.pcg4d(*k)), ref(*k))
        u = F.unit(5, np.arange(200000), 1, 2)[0]; k = F.poisson(np.full(200000, 3.3), u); self.assertAlmostEqual(k.mean(), 3.3, 1); self.assertAlmostEqual(k.var(), 3.3, 1)

    def test_only_time_and_camera_matter(self):
        """Forwards, backwards, from a long window or a single instant: the same lenses, to the last bit."""
        t = [900., 20., -4000., 900.3]; a = [FD.active(ST, G.SUN, x) for x in t]; b = [FD.active(ST, G.SUN, x) for x in t[::-1]][::-1]
        for x, y in zip(a, b): np.testing.assert_array_equal(x['id'], y['id']); np.testing.assert_array_equal(x['u'], y['u'])
        wide = FD.candidates(ST, G.SUN, 0., 1000.); c = FD.active(ST, G.SUN, 900., wide); o, p = np.argsort(c['id']), np.argsort(a[0]['id'])
        np.testing.assert_array_equal(c['id'][o], a[0]['id'][p]); np.testing.assert_allclose(c['u'][o], a[0]['u'][p], rtol=1e-9); self.assertGreater(len(o), 1)

    def test_rate_and_depth(self):
        """The drawn events have the rate, durations and optical depth of the direct integral."""
        yr = 30; e = FD.events(ST, G.SUN, 0, yr * YR); r = G.sightline(1.087, -2.389); n = len(e['t0']); g = n / 200000 / yr
        self.assertLess(abs(g / r['gamma'] - 1), 3.5 / n**.5 + .03); tau = np.sum(np.pi / 2 * e['te']) / 200000 / (yr * YR); s = np.sqrt(np.sum(e['te']**2)) / np.sum(e['te'])
        self.assertLess(abs(tau / r['tau'] - 1), 3.5 * s + .06); self.assertLess(FD.stats['lost'] / FD.stats['want'], .02)
        u = np.sort(e['u0']); self.assertLess(np.abs(u - (np.arange(n) + .5) / n).max(), 1.7 / n**.5)       # impact parameters uniform

    def test_flight_is_smooth(self):
        """Fly 60 AU across many patch borders in a field made absurdly dense on purpose, then close in on the twelve largest
        changes of light by halving. A pop would keep its size; every one of these shrinks away."""
        n = 800; st = {k: v[:n] for k, v in ST.items()}; st['cell'] = np.zeros(n, int); fd = F.Field(H=8., edge=.12, pbh=3000., mpbh=.5); fd.cls = fd.cls[-1:]
        def light(x):
            a = fd.active(st, G.SUN + np.array([0, x, 0]) / KPC_AU, 50., umax=30.); f = np.zeros(n); np.add.at(f, a['star'], single.excess(np.maximum(a['u'], .5))); return f
        f = np.array([light(x) for x in range(61)]); d = np.abs(np.diff(f, axis=0)); self.assertGreater((f > .05).sum(), 100)
        for k in np.argsort(-d.ravel())[:12]:
            i, s = divmod(k, n); lo, hi, a, b = float(i), i + 1., f[i, s], f[i + 1, s]
            for _ in range(9):
                m = (lo + hi) / 2; c = light(m)[s]
                if abs(a - c) > abs(b - c): hi, b = m, c
                else: lo, a = m, c
            self.assertLess(abs(a - b), .02 * d[i, s])

    def test_pairs_against_all(self):
        rng = np.random.default_rng(4); n = 4000; d = rng.uniform(.05, .5, 60); L, B = rng.uniform(.6, 1.6, 60), rng.uniform(-2.9, -1.9, 60)
        lens = dict(x=G.SUN + d[:, None] * G.direction(L, B), v=G.VSUN + rng.normal(0, 40, (60, 3)), m=rng.uniform(1e4, 1e7, 60)); st = dict(x=ST['x'][:n], v=ST['v'][:n])
        p, t, u, tests = F.pairs(lens, st, G.SUN, 0., 20 * YR); q = np.stack(np.meshgrid(np.arange(60), np.arange(n), indexing='ij'), -1).reshape(-1, 2)
        t2, u2 = F.closest(lens, st, q, G.SUN, 0., 20 * YR); s = u2 < F.UMAX; self.assertGreater(s.sum(), 50); self.assertEqual({tuple(a) for a in p}, {tuple(a) for a in q[s]}); self.assertLess(tests, 60 * n / 4)

    def test_drawn_and_hidden_share(self):
        """Every lens belongs wholly to the drawn objects near the camera, wholly to the crowd far away, and to both in shares that
        sum to one between; hidden lenses inside the radius have no effect."""
        d = np.linspace(.01, 4, 500); s = F.near_share(d, 2.); np.testing.assert_allclose(s[d < 1.6], 1); np.testing.assert_allclose(s[d > 2.4], 0); self.assertLess(np.abs(np.diff(s)).max(), .02)
        st = {k: v[:30000] for k, v in ST.items()}; a, b = F.Field(), F.Field(explicit=3.); c = a.candidates(st, G.SUN, 0., 0.); _, m, dl, _, ok = a.state(c, st, G.SUN, 0.); _, n, *_ = b.state(c, st, G.SUN, 0.)
        o = ok & (m > 0); np.testing.assert_allclose((n[o] / m[o])**2, 1 - F.near_share(dl[o], 3.), atol=1e-9)
        lens = dict(x=G.SUN + np.array([[-1., 0, -.02], [-3., 0, -.02]]), v=np.zeros((2, 3)), m=np.full(2, 1e9)); p, *_ = F.pairs(lens, st, G.SUN, 0., YR, near=2.); self.assertEqual(set(p[:, 0]) - {0}, set())

    def test_wide_pairs(self):
        """Stars of a wide pair each have their own event: with the companion in place, the light still
        peaks when the list says, and equals one point lens to the companion's shear."""
        T = 30 * YR; st = {k: v[:100000] for k, v in ST.items()}; c = FD.candidates(st, G.SUN + G.VSUN * T / 2 * KMS / KPC_AU, 0., T, G.VSUN); e = FD.events(st, G.SUN, 0., T, umax=.7, c=c); n = 0
        for i in np.where(e['part'] > 0)[0]:
            s = systems.System(e['id'][i], e['m1'][i], e['q'][i], e['re'][i], e['part'][i]); t = np.linspace(-1, 1, 401) * e['te'][i]; p, _ = FD.path(c, st, G.SUN, e['cand'][i], e['t0'][i] + t)
            z, w = s.at(e['t0'][i] + t); g = w[1] / abs(z[200, 1])**2; q = np.abs(p - w[1] / np.conj(z[:, 1])); self.assertLess(abs(q[200] - e['u0'][i]), .02 * e['u0'][i] + 1e-3)
            if g < .03: A = multi.magnify(p, z, w)[0]; self.assertLess(abs(t[np.argmax(A)]) / e['te'][i], .06); self.assertLess(np.abs(A / single.amp(q) - 1).max(), .003 + 4 * g); n += 1
        self.assertGreater(n, 2)

    def test_primordial_default_off(self):
        self.assertEqual(FD.pbh, 0); st = {k: v[:50000] for k, v in ST.items()}
        e = F.Field(pbh=1., mpbh=.1).events(st, G.SUN, 0, 40 * YR); self.assertGreater((e['kind'] == G.PBH).sum(), 3)
