"""Pieces of ice, their light, and the ring's middle-distance structure. python3 -m pytest tests/test_ice.py -q"""
import os, sys, numpy as np, pytest
from numba import njit
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import nearby as N, pieces as PC, packing, structure as ST, scene as S, ringmodel as RM, whitecard as WC, handover as HO
@njit
def worst(P, L):
    w = 0.; touch = 0
    for i in range(len(P)):
        t = 0
        for j in range(len(P)):
            if i == j: continue
            dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; dx -= L * np.round(dx / L); dy -= L * np.round(dy / L); d = np.sqrt(dx * dx + dy * dy + (P[i, 2] - P[j, 2])**2) / (P[i, 3] + P[j, 3]); w = max(w, packing.CONTACT - d); t |= d < packing.CONTACT * 1.03
        touch += t
    return w, touch / len(P)
@pytest.mark.parametrize('kind', ['A', 'C'])
def test_pieces_touch_and_do_not_overlap(kind):
    T = N.tile(N.KIND[kind]['block']); w, t = worst(T.P, T.L); assert w < 1e-6; assert t > (.8 if kind == 'A' else .5), t
def test_block_is_made_from_its_seed_alone():
    a = (9, 16., .3, 2., 2.9, 1., 2., 1.); fn = [f for f in os.listdir(os.environ.get('ROSSE_GIANT_CACHE', '/tmp'))]; p = packing.Tile(*a).P; 
    for f in set(os.listdir(os.environ.get('ROSSE_GIANT_CACHE', '/tmp'))) - set(fn): os.remove(os.path.join(os.environ.get('ROSSE_GIANT_CACHE', '/tmp'), f))
    assert np.array_equal(p, packing.Tile(*a).P)
def test_ring_is_about_ten_metres_thick():
    for k in 'AB': z = np.abs(N.tile(N.KIND[k]['block']).P[:, 2]); assert 6 < 2 * np.percentile(z, 90) < 16
def test_wake_mean():
    p = np.random.default_rng(1).uniform(-3e4, 3e4, (120000, 2))
    for f in (.3, 20., 60.): assert abs(np.mean([PC.wake(x, y, f, .9) for x, y in p]) - 1) < .02
@pytest.mark.parametrize('kind', ['A', 'B', 'CD'])
def test_pieces_match_the_sheet(kind):
    """The hand-over: mean light within 3 % from 10 m to 8 km."""
    o, h = HO.ratios(kind, heights=(10., 500., 8000.)); assert np.all(np.abs(o[:, 0] - 1) < .03), o
def test_open_share_is_the_sheets():
    s = RM.saturn(); p = N.Place(s, 128e6, 'A', S.sun_at(24, 34), quiet=True, npos=60); assert abs(N._open(p, p.sc, p.flat, 40000) - np.exp(-p.tau)) < .01
def test_glint_count():
    """Faces lying at random, counted one by one, against glint(). Large tolerance on the solid angle so that enough of them hit."""
    n, o = PC.glint(1e-3, .02, sun=.05); g = np.random.default_rng(2); z = g.random(4000000); half = np.sqrt(o / np.pi) / 2; hit = (np.arccos(z) < half).mean(); assert abs(hit * .02 / 1e-6 / n - 1) < .06
def test_white_card_prints_white_and_b_ring_bright():
    s = RM.saturn(); c, rgb, _ = WC.ring_if(s, 107000., 26, 26, 6.); assert .45 < c[1] < .65; assert WC.printed([1, 1, 1], 1.4).min() > 235; assert WC.printed(rgb, 2.2).max() > 225
def test_structure_leaves_quiet_rings_alone_and_edges_wave():
    q = np.array([ST.form(105000., f, 1., 11.)[:3] for f in np.linspace(0, 6, 50)]); assert np.all(q[:, 0] == 105000.) and np.all(q[:, 1:] == 0)
    z = [ST.form(136505 + 18.5, f, .5, 11.)[2] for f in np.linspace(.895, .8999, 400)]; assert .4 < max(z) < 2.          # km: about 1 seen
    z = [max(ST.form(r, f, .5, 11.)[2] for r in np.arange(117440, 117560, 2.)) for f in np.linspace(.6, .9, 200)]; assert 1.5 < max(z) < 4.5       # km: 2.5 to 4 published
def test_middle_structure_keeps_the_depth():
    """Straw and wakes shift matter about but add none: mean depth within 6 %."""
    g = np.random.default_rng(4); m = np.mean([np.exp(ST.form(r, f, .1, 11.)[1]) for r, f in zip(g.uniform(128000, 131000, 40000), g.uniform(2, 5, 40000))]); assert abs(m - 1) < .06, m
