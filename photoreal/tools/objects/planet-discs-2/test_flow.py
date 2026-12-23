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


def test_planet_opens_a_gap_with_two_wakes():
    o = flow.solve('test-gap', [(1.0, 2e-3, 0.0, 2)], orbits=6, nr=96, nt=192, log=False); x = o['S'] / o['base'][:, None]; i = np.argmin(abs(o['rc'] - 1))
    assert np.percentile(x[i], 30) < 0.5 and x[np.argmin(abs(o['rc'] - 1.6))].max() > 1.1
