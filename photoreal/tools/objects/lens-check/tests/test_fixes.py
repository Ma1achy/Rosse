"""Faults found in the code under test, each with the case that showed it. Limits in pixels (60 degrees over 3024)."""
import math
import numpy as np
import cases as K, holes as H, joins as J, ours as O, skies as S, truth as T


def test_shadow_edge_at_high_spin():
    """Capture was called 1.5% outside the horizon, which at spin 0.998 is outside the prograde photon orbit: 1.1 px."""
    for r in (2.1, 6., 30.): assert np.abs(H.edge_ours(r, 90., .998)).max() < .01


def test_camera_near_the_spin_axis():
    """sin^2 was taken as 1 - cos^2: thousands of pixels wrong at 1e-7 rad from the axis."""
    d = np.random.default_rng(1).normal(size=(5000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for th in (1e-3, 1e-5, 1e-7):
        st, D, _ = T.sky(6., th, d, .998); so, E, _ = O.hole_sky(6., th, d, .998); k = (st == 0) & (so == 0); assert np.percentile(S.angle(D, E)[k] / S.PIX, 99) < .02


def test_no_step_where_one_bend_meets_the_integrator():
    """The second-order turn was shared along the ray like the first: steps of 0.13 to 0.18 px, 0.024 px everywhere."""
    az = np.linspace(0, 6.28, 60)
    for a in (0., .998):
        for rho in (700., 1e4, 1e6):
            r = O.r_of(rho, a); q = math.asin(150 / rho); e = [J.err(r, 1.5, a, np.full(60, q * (1 + s)), az) for s in (-3e-9, 3e-9)]; assert np.nanmax(np.linalg.norm(e[1] - e[0], axis=1)) < .05
        ps = np.linspace(.5, 3., 60); assert np.nanmedian(np.linalg.norm(J.err(30., 1.5, a, ps, az), axis=1)) < .005


def test_hard_surface():
    """Chords between knots cut the corner: 0.4 to 96 px."""
    y = np.linspace(-.3, .3, 41); X, Y = np.meshgrid(y, y); d = np.stack([-np.ones_like(X), X, Y], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); t, A = K.surf_true(20., 6., d); k = np.isfinite(A); o = K.surf_ours(20., 6., d)
    assert (np.isfinite(o[..., 0]) == k).all() and np.percentile(S.angle(o[k], t[k]) / S.PIX, 99) < .02


def test_bend_of_a_cluster_is_not_lost_behind_a_nearer_galaxy():
    K.OUT.clear(); K.nested(); v = [x['worst_error'] for x in K.OUT.values()]; assert max(v) < .05                 # was 3.6 arcsec


def test_disc_places_and_colour():
    t = math.radians(75); F = S.basis(-np.array([math.sin(t), 0, math.cos(t)])); d = S.view(F, 40, 90, 60); c, Z, lam, w = T.planes(50., t, d, .9); G = K.disc_ours(50., t, .9, d, K.P.DENSE)
    m = (Z[..., 0, 0] > 2.4) & (Z[..., 0, 0] < 40); p, q = Z[..., 0, 0] * np.exp(1j * Z[..., 0, 1]), G[..., 0, 0] * np.exp(1j * G[..., 0, 1]); assert np.isfinite(G[..., 0, 0][m]).all() and np.abs(p - q)[m].max() < .002


def test_two_holes_at_nearly_the_same_distance():
    """Bends are placed past the closest approach; the farther-off hole, taken first, ran the leg past the nearer one: 33 px."""
    P = O.P; x = np.array([3e4, 0, 0.]); D = np.array([[0, 0, 5e3 + b] for b in (-300, -150, -80, 80, 100, 150)]) - x; D /= np.linalg.norm(D, axis=1)[:, None]; R = []
    for shared in (True, False):
        hs = [P.hole((0, 0, z), .5) for z in (-5e3, 5e3)]; L = P.Lenses()
        for h in (P.group(hs, 600.) if shared else hs): L.add(h)
        R.append(O.final(x, D, L)[2])
    assert S.angle(*R).max() / S.PIX < .05


def test_reference_file():
    """The numbers kept for the engine, asked of the present code. Charge is not in it yet."""
    import json, os
    F = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'reference', 'lens.json'))); n = 0
    for q in F['rays']:
        if q['charge']: continue
        so, E, _ = O.hole_sky(q['r'], q['theta'], np.array(q['view'])[None], q['spin']); assert bool(so[0]) == q['captured']
        if q['captured']: continue
        g = H.stretch(q['r'], q['theta'], np.array(q['view'])[None], np.array(q['sky'])[None], q['spin'])[0]; assert S.angle(E[0], np.array(q['sky'])) / max(g, 1e-9) / S.PIX < .1; n += 1
    assert n > 60


def test_stored_sky_has_no_seam():
    """Third and coarser levels were up to 0.8 px off along cube-face edges."""
    import background as G, storedsky as Z
    d = np.random.default_rng(0).normal(size=(60000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; m, n = G.coded(256, 4), 256
    for _ in range(2): m = Z.downsample(m, n, 4); n //= 2
    a = np.sort(np.abs(d), 1); ed = a[:, 1] / a[:, 2] > 1 - 2 / n; e = S.angle(G.ask(m, n, 4, d), d); assert e[ed].max() < 1.5 * e[~ed].max()
