import numpy as np
import pytest
import cosmology as co
import web


def test_no_seams_any_order():
    a = web.linear([0, 0, 0], [72] * 3, 8, 1)
    b = web.linear([30, -9, 10], [36] * 3, 8, 1)
    assert np.abs(a[:, 30:66, 0:27, 10:46] - b[:, :, 9:36, :]).max() < 5e-5


def test_far_away_is_fine():
    """Ten billion cells out: same statistics, different matter, no repeat."""
    f = web.linear([10**10, -(10**10), 7], [48] * 3, 8, 1, False)[0]
    g = web.linear([0, 0, 7], [48] * 3, 8, 1, False)[0]
    assert np.isfinite(f).all() and 0.7 < f.std() / g.std() < 1.4
    assert abs(np.corrcoef(f.ravel(), g.ravel())[0, 1]) < 0.1


def test_bands_sum_to_one():
    k = np.geomspace(1e-4, web.np.pi / 4 / web.spacing(8), 300)
    assert np.allclose(sum(web._window2(k, b) for b in range(10)), 1, atol=1e-6)


def test_variance_and_displacement():
    f = web.linear([0] * 3, [128] * 3, 8, 3)
    k = np.geomspace(1e-4, 10, 5000)
    W = sum(web._window2(k, b) for b in range(9))
    want = np.sqrt(np.trapezoid(co.power(k) * W * k**3, np.log(k)) / 2) / np.pi
    assert abs(f[0].std() / want - 1) < 0.06
    div = sum(web._d(f[a + 1], a, 2.0) for a in range(3))[4:-4, 4:-4, 4:-4]
    d = f[0][4:-4, 4:-4, 4:-4]
    assert np.corrcoef(div.ravel(), d.ravel())[0, 1] < -0.999
    assert abs(-(div * d).sum() / (d * d).sum() - 1) < 0.02


@pytest.fixture(scope="module")
def H():
    return web.halos([0, 0, 0], 40.0, 10, 1, coarsest=7)


def test_same_haloes_from_another_box(H):
    """Asked for from a different box, the same haloes come back."""
    G = web.halos([12, 10, 8], 20.0, 10, 1, coarsest=7)
    key = lambda h, i: {(int(h.level[j]), *map(int, h.cell[j]), round(float(h.R[j]), 3)): (float(h.D[j]), float(h.D_end[j])) for j in i}
    inside = lambda h: np.flatnonzero(np.all((h.q > np.array([15, 13, 11])) & (h.q < np.array([29, 27, 25])), 1) & (h.R < 1.7))
    a, b = key(H, inside(H)), key(G, inside(G))
    assert len(a) > 15 and a.keys() == b.keys()
    assert max(abs(a[k][0] - b[k][0]) for k in a) < 1e-3


def test_trees(H):
    p = H.parent >= 0
    assert (H.M[H.parent[p]] > H.M[p]).all()
    assert (H.D_end[p] >= H.D[p]).all()
    j = H.main[H.main >= 0]
    assert np.array_equal(H.D_end[j], H.D[H.parent[j]])      # hand-over without gap or overlap
    for z in (0.0, 2.0, 5.0):
        i = web.alive(H, z)
        assert len(np.unique(web.names(H, i))) == len(i)     # one name, one galaxy


def test_growth_is_smooth(H):
    """No galaxy's main halo loses mass, and none jumps within a small step."""
    z = np.linspace(3, 2.9, 5)
    i = web.alive(H, 3.0)
    i = i[H.D_end[i] > co.growth(2.9)]
    m = np.stack([web.mass_now(H, i, q) for q in z])
    r = m[1:] / m[:-1]
    assert (r > 0.999).all() and np.quantile(r, 0.98) < 1.15


def test_members_have_hosts(H):
    m = web.members(H, 0.5)
    sat = np.isfinite(m.infall)
    assert sat.any()
    d = np.linalg.norm(m.x[sat] - H.position(m.host[sat], 0.5), axis=1)
    host = {int(i): M for i, M in zip(m.i[~sat], m.M[~sat])}
    rv = np.array([co.r200(host[int(j)], 0.5) * 1.5 for j in m.host[sat]])          # comoving
    assert np.median(d / rv) < 1.3                          # fresh arrivals are still falling in


def test_noise_is_frozen():
    """cloud/cmb builds its sky from these very numbers: they may not change."""
    w = web.white_noise([-3, 5, 1000], [2, 2, 2], 4, 1)
    assert np.allclose(w.ravel()[:4], FROZEN, atol=1e-5)


FROZEN = [1.116899, -0.391682, 0.416229, 1.049383]
