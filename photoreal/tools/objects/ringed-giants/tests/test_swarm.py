"""Pieces without a repeated block: places, motion, directions, light. python3 -m pytest tests/test_swarm.py -q"""
import os, sys, numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import swarm as W, norepeat as N, ringrecord as R
def kind(k='A', tau=.5, r=128e6, d=1, **o): om, ka, nu = W.rates('saturn', r, 60268e3); return W.pack(dict(W.KIND[k], **o), tau, om, ka, nu, d, 7, W.eta(k)), om
def disc(K, half, t=0., at=(0., 0.), steps=112):
    b = W.pieces(K, W.want((*at, 50.), near=half, half=.0001, pix=1e-9, far=half * 1.85), t, steps); return b[np.hypot(b['p'][:, 0], b['p'][:, 1]) < half + 5]      # the outer 45 % is a hand-over: cut it off
def mains(b): b = b[b['main'] == 1]; return {(int(c), int(i)): p for c, i, p in zip(b['cl'], b['id'], b['p'].astype(float))}

@pytest.mark.parametrize('k,tau', [('A', .5), ('C', .09)])
def test_no_period(k, tau):
    """Nothing stands out of the spectrum at any size, nor at the very cell sizes used; the old copied block fails the same test by far."""
    K, _ = kind(k, tau, ncl=5); h, n = 180., 720; b = disc(K, h * 1.42); M = N.raster(b['p'][:, 0], b['p'][:, 1], b['r'] * np.sqrt(K[15]), h, n); d, F, _ = N.peaks(M, h); assert d['spec'] < 2 * d['expect'], d; assert d['auto'] < .30; W.KIND['_'] = dict(W.KIND[k], ncl=5); l = N.lanes(K, '_', F, h); del W.KIND['_']; assert l.max() < d['expect'], l
    o = N.peaks(N.old_block(h, n), h)[0]; assert o['spec'] > 5 * o['expect'] and o['auto'] > .9
def test_same_place_same_pieces_for_every_viewer():
    K, _ = kind(ncl=4); a, b = mains(disc(K, 90.)), mains(disc(K, 90., at=(35., -20.))); q = [(p, b[i] + [35., -20., 0]) for i, p in a.items() if i in b and np.hypot(*p[:2]) < 45]; near = [i for i, p in a.items() if np.hypot(*p[:2]) < 30]; assert all(i in b for i in near); d = np.linalg.norm(np.array([x - y for x, y in q]), axis=1); assert len(q) > 200 and np.percentile(d, 99) < .02
def test_far_away_only_drops_small_ones():
    """A coarse view must keep the large pieces where a fine view has them."""
    K, _ = kind(ncl=5); f = mains(disc(K, 60.)); w = W.want((0, 0, 50.), near=60., half=.0001, pix=6e-3, far=111.); c = mains(W.pieces(K, w)); big = [i for i in c if i[0] == 0 and np.hypot(*c[i][:2]) < 40]; assert len(big) > 10; assert max(np.linalg.norm(c[i] - f[i]) for i in big) < .02
def test_motion_has_no_hop_and_no_reset():
    K, om = kind(ncl=4)
    for T in (1000., 4.5e4 * 50000):
        X = [mains(disc(K, 80., T + 25. * q)) for q in range(3)]; ks = [i for i, p in X[1].items() if np.hypot(*p[:2]) < 60]; assert all(i in X[0] and i in X[2] for i in ks); P = np.array([[x[i] for i in ks] for x in X]); assert np.linalg.norm(P[2] - 2 * P[1] + P[0], axis=1).max() < .5; assert np.median(np.linalg.norm(P[1] - P[0], axis=1)) / 25 < .012
@pytest.mark.parametrize('d', [1, -1])
def test_inner_pieces_overtake(d):
    """Drift along the ring is -1.5 n x, and turns round for a ring that runs the other way."""
    K, om = kind('C', .09, 83.2e6, d, ncl=4); T = 2 * np.pi / (om * K[W.FIELDS.index('kap')]); a, b = mains(disc(K, 120.)), mains(disc(K, 160., T)); q = np.array([(a[i][0], b[i][1] - a[i][1]) for i in a if i in b and abs(a[i][0]) < 9]); s = np.polyfit(q[:, 0], q[:, 1] / T, 1)[0]; assert len(q) > 25; assert abs(s / (-1.5 * om * d) - 1) < .25, s
def test_wakes_keep_the_mass():
    n = [np.mean([(np.hypot(*disc(kind(ncl=3, wake=w)[0], 260., at=(x, 0.))['p'][:, :2].T) < 250).sum() for x in (0., 5e4)]) for w in (0., .7)]; assert abs(n[1] / n[0] - 1) < .06, n
def test_few_pieces_run_into_each_other():
    from scipy.spatial import cKDTree
    K, _ = kind(ncl=5); b = disc(K, 45.); i, j = cKDTree(b['p']).query_pairs(3., output_type='ndarray').T; q = b['unit'][i] != b['unit'][j]; i, j = i[q], j[q]; d = np.linalg.norm(b['p'][i] - b['p'][j], axis=1) / (b['r'][i] + b['r'][j]); assert len(np.unique(np.concatenate([i[d < .6], j[d < .6]]))) / len(b) < .05
def test_open_share():
    """Seen from above, the pieces leave about as much sky as exp(-depth); clumping leaves more, never less."""
    K, _ = kind('C', .09, 83.2e6, ncl=5); b = disc(K, 180.); M = N.raster(b['p'][:, 0], b['p'][:, 1], b['r'] * np.sqrt(K[15]), 120., 1200); assert abs((1 - M.mean()) - np.exp(-.09)) < .025
def pic(lamps, n=48): K, _ = kind(ncl=4); c = W.look((0, 0, 40.), 160., -50., 40.); return W.render(K, c, lamps, W.stuff((.7, .65, .55), W.KIND['A'], .5), n, n, 4, smooth=0)[0].mean((0, 1))
def test_suns_add_and_order_does_not_matter():
    a, b = dict(dir=W.sun_at(30, 40), rad=5e-4, rgb=(1, .9, .8)), dict(dir=W.sun_at(50, 200), rad=5e-3, rgb=(.3, .2, .6)); s, x, y, z = pic([a, b]), pic([a]), pic([b]), pic([b, a]); assert np.allclose(s, x + y, rtol=.02); assert np.allclose(s, z, rtol=.02)
def test_laplace_limits():
    p = R.WARM; assert R.laplace_tilt(p, .2 * R.laplace_radius(p)) < .1; assert abs(R.laplace_tilt(p, 8 * R.laplace_radius(p)) - p.tilt) < .1; assert 30 < R.laplace_radius(R.SATURN) < 50
def test_streams():
    s = R.SATURN; t1, v = R.stream_life(s, 2., 1e-6, 60.); t2, _ = R.stream_life(s, 2., 1e-5, 60.); assert abs(t1 / t2 - 10) < .01; assert R.stream_life(s, 2., 1., 180.)[0] < 1.; assert abs(v / (2 * 17.74e3 * np.sin(np.radians(30))) - 1) < .02
def test_nodes_turn_back_and_reverse_with_direction():
    s = R.SATURN; assert R.turning(s, 2., 10.)[0] < 0 < R.turning(s, 2., 170.)[0]
def test_ropes_do_not_change_the_sheets_mean_light():
    """Guards the hand-over: the far sheet with ropes must send on average what the plain sheet sends."""
    K, _ = kind(tau=.46); r = np.ones((60, 96, 4), np.float32); r[..., 3] = .46
    for eye in ((0, 0, 6000.), (2e4, -1e4, 6000.)): a = W.render(K, W.look(eye, 150, -40, 4.), [dict(dir=W.sun_at(24, -76), rad=5e-4, rgb=(1e-9,) * 3)], W.stuff((.7,) * 3, W.KIND['A'], .46), 96, 60, 2, ring=r, smooth=0, steps=0, fade=(50., 100.), near=1.)[0]; assert abs(a.mean() - 1) < .04 and a.std() > .05
def test_nothing_ends_at_a_line():
    """Share still drawn as pieces falls to nothing before the outer limit, for every size."""
    K, _ = kind(ncl=2); w = W.want((0, 0, 50.), near=400., half=.0001, pix=1e-9, far=400.); b = W.pieces(K, w, 0., 0); d = np.hypot(*b['p'][b['main'] == 1][:, :2].T); n = np.histogram(d, [200, 240, 320, 360, 400])[0] / np.pi / np.diff(np.array([200, 240, 320, 360, 400.])**2); assert n[0] > n[1] > n[2] > n[3] and n[3] < .15 * n[0]
