"""python3 -m unittest tests/test_matter.py (from the tool's folder). Needs build.sh first."""
import json, math, os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atoms, dense, matter as m, scope, sea, quartz
class Atoms(unittest.TestCase):
    def test_energies(s):
        for e in ('He', 'O', 'Si'): a = atoms.Atom(e); s.assertAlmostEqual(a.E / atoms.NIST[e], 1, delta=3e-6); s.assertAlmostEqual(a.scatter(1e-6), a.Z, delta=1e-5)
    def test_stored(s):
        J = json.load(open(dense.HERE + '/atoms.json')); s.assertEqual([J[e]['Z'] for e in ('H', 'C', 'O', 'Si')], [1, 6, 8, 14])
        q = np.exp(dense.tables()['q'])
        for e in ('H', 'O', 'Mg', 'Si'): s.assertAlmostEqual(np.trapezoid(2 * np.pi * q * q * dense.tables()[e], np.log(q)) / J[e]['Z'], 1, delta=.004)
    def test_hydrogen(s):
        g = np.linspace(-26, 26, 110); x, y, z = np.meshgrid(g, g, g, indexing='ij'); dv = (g[1] - g[0]) ** 3; a, b, c = (dense.orbital(*q, x, y, z) for q in ((2, 1, 0), (3, 2, 1), (3, 1, 0))); s.assertAlmostEqual((a * a).sum() * dv, 1, delta=2e-3); s.assertAlmostEqual((a * b).sum() * dv, 0, delta=1e-6); s.assertAlmostEqual((a * c).sum() * dv, 0, delta=2e-3)
        r2 = x * x + y * y + z * z; s.assertAlmostEqual((b * b * r2).sum() * dv, 126, delta=1.5)                  # <r^2> = n^2 (5 n^2 + 1 - 3 l (l + 1)) / 2
    def test_bond(s): s.assertAlmostEqual(dense.H2plus().E, -.6026342, delta=2e-5)
    def test_nuclei(s):
        r = np.linspace(0, 14, 4000)
        for e, (Z, *_, rms) in dense.NUC.items(): n = dense.nuclear(e, r); s.assertAlmostEqual(np.trapezoid(4 * np.pi * r * r * n, r), Z, delta=.01 * Z); s.assertAlmostEqual(math.sqrt(np.trapezoid(r ** 4 * n, r) / np.trapezoid(r * r * n, r)) / rms, 1, delta=.035)
        n = dense.nuclear('H', r); s.assertAlmostEqual(math.sqrt(np.trapezoid(r ** 4 * n, r) / np.trapezoid(r * r * n, r)), .8409, delta=1e-3)
class Stuff(unittest.TestCase):
    def test_quartz(s):
        A, b = m.quartz(); s.assertEqual([e for e, _ in b].count('Si'), 3); s.assertEqual([e for e, _ in b].count('O'), 6); E, P = m.fill((A, b), [-9] * 3, [9] * 3); si, o = P[E == m.IX['Si']], P[E == m.IX['O']]; c = si[np.argmin((si ** 2).sum(1))]; d = np.sort(np.linalg.norm(o - c, axis=1)); s.assertTrue(np.all(np.abs(d[:4] - 1.609) < .01) and d[4] > 3); s.assertAlmostEqual(3 * 60.084 / .60221408 / np.linalg.det(A), 2.65, delta=.01)
    def test_ice(s):
        box, E, P = m.ice(); O, H = P[E == m.IX['O']], P[E == m.IX['H']]; d = H[None] - O[:, None]; d -= box * np.round(d / box); r = np.linalg.norm(d, axis=2); s.assertTrue(np.all((r < 1.1).sum(1) == 2)); s.assertTrue(np.all(((r > 1.1) & (r < 1.9)).sum(1) == 2)); s.assertAlmostEqual(len(O) * 18.015 / .60221408 / box.prod(), .92, delta=.005); b2 = m.ice(seed=2)[2]; s.assertFalse(np.allclose(P, b2))
    def test_same_again(s): a, b = m.ice()[2], m.ice()[2]; s.assertTrue(np.array_equal(a, b)); a, b = m.siloxane((20, 20, 9))[1], m.siloxane((20, 20, 9))[1]; s.assertTrue(np.array_equal(a, b))
    def test_chlorophyll(s): E, X, i = m.chlorophyll(); s.assertEqual({e: int((E == m.IX[e]).sum()) for e in ('C', 'H', 'Mg', 'N', 'O')}, dict(C=55, H=72, Mg=1, N=4, O=5)); s.assertLess(i['bond error'], .12)
    def test_water(s):
        L, E, P = sea.brine(2, 1, 700); O = P[E == m.IX['O']]; d = O[None] - O[:, None]; d -= L * np.round(d / L); r = np.linalg.norm(d, axis=2)[np.triu_indices(len(O), 1)]; h, e = np.histogram(r, bins=np.arange(2, 8, .2)); c = (e[1:] + e[:-1]) / 2; g = h / (len(O) ** 2 / 2 / L ** 3 * 4 * np.pi * c * c * .2); s.assertAlmostEqual(c[np.argmax(g)], 2.8, delta=.15); s.assertTrue(1.9 < g.max() < 3.4); s.assertEqual((E == m.IX['Na']).sum(), 2); s.assertEqual((E == m.IX['Cl']).sum(), 2)
class Truth(unittest.TestCase):
    """What a zoom ends in is what the thing is made of."""
    def test_ends(s):
        i = dict(a=[1, 0, 0], b=[0, 1, 0], c=[0, 0, 1], right=[1, 0, 0], up=[0, 1, 0], axis=[0, 0, 1], centre_um=[-1.2, 33.3, -250.1]); E, P = quartz.atoms(i, 12, 8, lambda x, y: 0 * x); s.assertEqual({m.EL[e] for e in E}, {'Si', 'O', 'H'}); E, _ = m.siloxane((20, 20, 9)); s.assertEqual({m.EL[e] for e in E}, {'Si', 'O', 'C', 'H'}); s.assertEqual({m.EL[e] for e in m.ice()[1]}, {'O', 'H'})
    def test_sheets(s):
        i = dict(a=[1, 0, 0], b=[0, 1, 0], c=[0, 0, 1], right=[1, 0, 0], up=[0, 1, 0], axis=[0, 0, 1], centre_um=[0, 0, -250.]); h = quartz.sheets(np.linspace(-1, 1, 500), i); q = np.unique(np.round(np.diff(np.unique(np.round(h, 9))), 6)); s.assertEqual(list(q), [round(quartz.RHOMB / 10, 6)])
    def test_light_limit(s):
        v = scope.View(20., 200, 200, na=1.4, planes=1); s.assertAlmostEqual(v.psf(0, .55) * v.px, .21 * .55 / 1.4, delta=1e-9)
        x = (np.arange(400) + .5) * .01                                                                          # stripes finer than the limit vanish
        t = np.tile(.5 + .5 * np.sin(x * 2 * np.pi / .15), (64, 1)); b = scope.blur(t, v.psf(0, .55) * v.px / .01); s.assertLess(np.ptp(b[:, 100:300]), .02)
if __name__ == '__main__': unittest.main()
