import math
import numpy as np
import flow


def test_sheet_gravity_against_direct_sum():
    n, m = 24, 48; dl = 0.08; rc = np.exp(dl * np.arange(n)); S = np.random.default_rng(1).uniform(size=(n, m)); g = flow.Gravity(n, m, dl, rc, 0.05)
    ar, at = g(S); ph = 2 * math.pi * np.arange(m) / m; X, Y = rc[:, None] * np.cos(ph), rc[:, None] * np.sin(ph); M = S * rc[:, None]**2 * dl * 2 * math.pi / m
    for i, j in ((3, 5), (12, 0), (20, 40)):
        dx, dy = X - X[i, j], Y - Y[i, j]; f = M * (dx * dx + dy * dy + (0.05 * rc[i])**2)**-1.5; c, s = math.cos(ph[j]), math.sin(ph[j])
        assert abs((f * (dx * c + dy * s)).sum() / ar[i, j] - 1) < 1e-6 and abs((f * (-dx * s + dy * c)).sum() - at[i, j]) < 1e-6 * abs(ar[i, j])


def test_quiet_disc_stays_quiet_and_mass_is_kept():
    o = flow.solve('test-quiet', orbits=1.0, nr=64, nt=64, noise=0.0, log=False); x = o['S'] / o['base'][:, None]; ok = (o['rc'] > 0.3) & (o['rc'] < 3)
    assert np.abs(x[ok] - 1).max() < 0.02


def test_planet_clears_its_orbit_little_by_little():
    left = []
    for q, n in ((2e-3, 4), (2e-3, 12), (0.0, 4)):
        o = flow.solve('test-gap', [(1.0, q, 0.0, 2)], orbits=n, nr=96, nt=192, log=False); x = o['S'] / o['base'][:, None]
        far = np.cos((np.arange(192) + 0.5) / 192 * 2 * np.pi - o['planets'][0, 2]) < 0.8; left.append(x[abs(o['rc'] - 1) < 0.12][:, far].mean())
    assert left[1] < left[0] - 0.15 and left[1] < 0.7 and abs(left[2] - 1) < 0.01      # measured 0.856, 0.581, 1.000
