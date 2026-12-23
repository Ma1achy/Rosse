import numpy as np
import cosmology as co
import gas


def test_ages_and_distances():
    assert abs(co.AGE - 13.79) < 0.03                       # Planck 2018
    assert abs(co.age(1090) * 1e6 - 373) < 6                # thousand years
    assert abs(co.comoving(1090) - 13870) < 60
    z = np.linspace(0.5, 3, 500)
    assert abs(z[np.argmax(co.angular_distance(z))] - 1.6) < 0.05
    assert np.allclose(co.z_at_age(co.age(np.array([0.5, 6, 40]))), [0.5, 6, 40], rtol=1e-3)


def test_growth_limits():
    # matter era: D proportional to 1/(1+z); today slowed by dark energy
    assert abs(co.growth(10) / co.growth(20) / (21 / 11) - 1) < 0.01
    assert abs(co.growth_rate(0.0) - 0.3111**0.55) < 0.01
    assert abs(co.sigma_r(8 / co.H) - co.S8) < 1e-3


def test_recombination():
    assert 0.08 < co.free_electrons(1090) < 0.2
    assert 1e-4 < co.free_electrons(100) < 4e-4
    assert abs(co.t_gas(20.0) - 9.3) < 0.5                  # adiabatic since z ~ 150


def test_hydrogen_line_and_reionisation():
    assert 0.040 < gas.optical_depth() < 0.062              # Planck: 0.054 +- 0.007
    assert gas.ionised_mean(5.0) > 0.99
    z = np.linspace(40, 200, 600)
    t = gas.brightness21(z)
    assert -48 < t.min() < -36 and 80 < z[np.argmin(t)] < 95       # dark-age trough
    z = np.linspace(8, 35, 600)
    t = gas.brightness21(z, x_ion=gas.ionised_mean(z))
    assert -201 < t.min() < -40


def test_forest():
    assert 0.6 < gas.transmission(np.array([0.1216 * 3.95]), 3.0)[0] < 0.78
    assert gas.transmission(np.array([0.1216 * 7.5]), 7.0)[0] < 1e-3
    assert gas.transmission(np.array([0.2 * 4]), 3.0)[0] == 1.0
