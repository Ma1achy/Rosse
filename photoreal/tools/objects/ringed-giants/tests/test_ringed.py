"""Known limits. python3 -m pytest tests -q"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import slab, ringmodel as RM, scene as S, boulders as B, globe as GL
def test_layer_keeps_all_light():
    """White grains: what leaves both faces plus the direct beam equals what came in."""
    x, w = np.polynomial.legendre.leggauss(24); mu = (x + 1) / 2; w = w / 2
    for t, m0 in ((.3, .5), (2., .4), (4., .9)):
        o = slab.solve(t, m0, np.array([1.]), mu, n=96); G = np.array([[slab.first(t, m0, m, k == 0) for m in mu] for k in (0, 1)]) / 4; up = 2 * ((o[:, 0] + G) * mu * w).sum(); assert abs(up + np.exp(-t / m0) * m0 - m0) < .006 * m0
def test_thin_layer_first_order():
    assert np.isclose(slab.first(1e-5, .4, .3, True), 1e-5 / .3, rtol=1e-3); assert np.isclose(slab.first(1e-5, .4, .3, False), 1e-5 / .3, rtol=1e-3); assert np.isfinite(slab.first(1., .4, .4, False))
def test_phase_law_is_normalised():
    a = np.linspace(0, np.pi, 20001); c = S.ring_phase(3.09); assert abs(np.trapezoid(c * (np.pi - a)**3.09 * np.sin(a), a) / 2 - 1) < 1e-3; D = np.array([S.pdust(np.cos(q)) for q in a]); assert abs(np.trapezoid(D * np.sin(a), a) / 2 - 1) < 2e-2
def test_saturn_edges():
    s = RM.saturn().sheets[0]; km = (s.r0 + s.dr * np.arange(s.tau.size)) * 60268; at = lambda k: np.interp(k, km, s.tau); m = lambda a, b: s.tau[(km > a) & (km < b)].mean()
    assert at(133580 + 60) < .01 and at(136505) < .02 and at(117650) < .01 and .05 < m(76000, 90000) < .35 and 1.0 < m(92500, 98500) < 1.6 and m(105000, 109500) > 3.5 and .02 < m(118000, 122000) < .2 and .35 < m(123000, 136000) < .9
def test_box_average_is_exact():
    s = RM.saturn(); t = S.RingTab(s, .4, [.2, .5]); q = t.sheets[0]; T = np.exp(-s.sheets[0].tau / .4); i = slice(20000, 20400); r = q[0] + q[1] * (20199.5); assert np.isclose(S.box(q[5], r, 400 * q[1], q[0], q[1], q[2], 1.), T[i].mean(), rtol=1e-6)
def test_shadow_edge():
    s = np.array([1., 0, 0]); f = lambda y, d, H=1e-3, th=5e-4: S.planet_shadow(-d, 1 + y, 0., s, 1., th, H); assert f(.0, -2.) == 1. and f(.08, 2.) > .97 and f(-.2, 2.) < 1e-3; v = [f(y, 2.) for y in np.linspace(-.03, .03, 200)]; assert np.all(np.diff(v) >= -1e-9) and max(np.diff(v)) < .06
def test_far_globe_cannot_hide_the_star(): assert S.planet_shadow(-4000., 0., 0., np.array([1., 0, 0]), 1., 1e-3, 1e-3) > .9
def test_moon_shadow_is_smooth():
    m = np.array([[3., 0, 0, .01, 1, 0]]); v = [S.moon_shadow(0., y, 0., np.array([1., 0, 0]), m, 5e-4) for y in np.linspace(0, .02, 200)]; assert v[0] == 0 and v[-1] == 1 and np.all(np.diff(v) >= 0)
def test_wakes_do_not_change_the_mean():
    g = np.random.default_rng(1); p = g.uniform(-4e4, 4e4, (60000, 2)); 
    for w in (.5, 30., 400.): assert abs(np.mean([B.wakes(x, y, w, .75) for x, y in p]) - 1) < .06
def test_boulders_block_the_right_share():
    """Counted misses straight down through one octave against exp(-tau)."""
    g = np.random.default_rng(2); d = np.array([.1, .05, -1.]); d /= np.linalg.norm(d)
    for tk in (.03, .10):
        n = 40000; o = np.array([[*g.uniform(-4e3, 4e3, 2), 60.] for _ in range(n)]); m = sum(B.hit(o[i], d, 0., 200., 2, 1., tk, 0., 0., 3, 0.)[0] < 1e29 for i in range(n)); T = 1 - m / n; assert abs(-np.log(T) * abs(d[2]) / tk - 1) < .13, (tk, T)
def test_ring_seen_edge_on_vanishes_but_holds_light():
    t = np.array([slab.first(1., .3, m, True) for m in (.01, .1, .5)]); assert t[0] > t[1] > t[2]
def test_flight_moves_smoothly():
    """The path once swung the whole flown distance round with the heading, which made the ring jump by kilometres a frame."""
    import flight as F
    p = np.array([F.travelled(i) for i in range(F.N)]); step = np.linalg.norm(np.diff(p, axis=0), axis=1); a = np.array([F.path(i / (F.N - 1))[0] for i in range(F.N - 1)]); assert np.all(step < .0095 * a + .01); assert np.abs(np.diff(step)).max() < 60
