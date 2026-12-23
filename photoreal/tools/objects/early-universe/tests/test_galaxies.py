import numpy as np
import cosmology as co
import film
import galaxies as ga
import galaxy_view as gv
import light


def rec(z, M=8e11, n=400):
    ids = np.arange(1, n + 1, dtype=np.uint64) * np.uint64(7919)
    M = np.full(n, M)
    return ga.record(ids, M, ga.mean_growth(M, z), z)


def test_same_galaxy_any_order():
    a = rec(2.0)
    b = ga.record(a["id"][::-1], a["Mh"][::-1], a["dMdt"][::-1], 2.0)
    assert np.array_equal(a["sfr"], b["sfr"][::-1])


def test_smooth_in_time():
    t = 3.0
    z0, z1 = float(co.z_at_age(t)), float(co.z_at_age(t + 0.0005))
    a, b = rec(z0), rec(z1)
    for k in ("Ms", "re", "sfr", "mu", "auv"):
        assert np.abs(np.log((b[k] + 1e-9) / (a[k] + 1e-9))).max() < 0.05, k


def test_ages_differ_the_right_way():
    a, b = rec(0.0), rec(3.0)
    m = lambda r, k: np.median(r[k])
    assert m(b, "mu") > 5 * m(a, "mu") and m(b, "clumpy") > m(a, "clumpy")
    assert m(b, "re") < 0.6 * m(a, "re") and m(b, "thick") > m(a, "thick")
    assert a["bar"].mean() > b["bar"].mean()


def test_spectrum_calibration():
    # 100 Myr of steady star formation: published UV calibration within 30 %
    p = light.population(0.1, 0.0)
    assert abs(p[np.argmin(abs(light.WAVE - 0.15))] * 1e8 * ga.K_UV - 1) < 0.3


def test_white_is_white():
    c = film.to_rgb(light.WAVE, light.planck_nu(5800) / np.interp(0.55, light.WAVE, light.planck_nu(5800)))
    assert np.ptp(c) < 0.05


def test_light_is_conserved_without_dust():
    """The march plus the points send out the light in the record."""
    r = rec(2.2, 3e11, 20)
    g = gv.pick(r, 3)
    s0 = gv.setup(g)
    keep = gv.setup

    def clear(q):
        s = keep(q)
        s["kap"] = s["kap"] * 1e-12
        return s

    gv.setup = clear
    try:
        img, tr, s = gv.render(g, 240, 200, incl=35, steps=160, width_kpc=22 * s0["Rd"], fov=6)
    finally:
        gv.setup = keep
    # pixel area at the galaxy; far camera, so nearly parallel rays
    area = (s["width"] / 240) ** 2
    got = img.sum((0, 1)) * area
    want = s0["E"].sum(0) + s0["stars"] + s0["nuc"]
    assert np.abs(got / want - 1).max() < 0.10, got / want


def test_thick_dust_hides_the_far_side():
    r = rec(2.6, 6e12, 200)
    i = int(np.argmax(r["sfr"] * (r["quiet"] < 0.1)))
    s = gv.setup(gv.pick(r, i))
    assert s["p"][12] > 0.4
    o = np.zeros(5)
    gv._fields(0.0, 0.0, 50.0, s["p"], s["c"], 3.0, s["seed"], np.ones(5))
    o[:] = 7.0
    gv._fields(3 * s["Rd"], 0.0, 9 * s["Rd"], s["p"], s["c"], 3.0, s["seed"], o)
    assert (o[1:] == 0).all()                              # nothing left over from another sample
