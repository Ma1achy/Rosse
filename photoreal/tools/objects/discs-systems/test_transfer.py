"""Radiative transfer against known limits. About a minute: python -m pytest test_transfer.py"""
import math
import numpy as np
import pytest
import dust
from core import *
from field import disc_params, dens, infall, AUCM
from transfer import *


def disc(**k): return disc_params(**{**dict(dust_mearth=30, rc=50, r_in=0.5, noise_amp=0.0), **k})


def test_mie_known_values():
    qe, qs, g = dust.mie(10.0, 1.5, 0.0)
    assert abs(qe - 2.8820) < 1e-3 and abs(qe - qs) < 1e-9                    # Wiscombe's table: 2.8820
    x = 0.01; assert abs(dust.mie(x, 1.5, 0.0)[1] / (8 / 3 * x**4 * (1.25 / 4.25)**2) - 1) < 1e-4


def test_millimetre_opacity_in_published_range():
    ka, ks, _ = dust.large(1250)
    assert 1.5 < ka < 3.2 and 0.8 < ks / (ks + ka) < 0.95                      # 2.0 cm2/g, albedo about 0.9, SECONDHAND


def test_disc_mass_is_what_was_asked():
    P, *rest = disc(); r = np.geomspace(0.35, 299, 400); m = np.zeros(2)
    for i in range(len(r) - 1):
        q = math.sqrt(r[i] * r[i + 1]); h = 10 * (q / 100)**1.2; z = np.linspace(-6, 6, 961) * h
        d = np.array([dens(P, *rest, q, 0.0, float(a)) for a in z]); m += np.trapezoid(d, z, axis=0) * 2 * math.pi * q * (r[i + 1] - r[i]) * AUCM**3
    got = m.sum() / 1000 / MEARTH; assert abs(got / 30 - 1) < 0.02, got


def test_infall_carries_a_constant_mass_flux():
    # Far outside the centrifugal radius the density is that of free fall, r^-1.5, round in angle.
    P, *_ = disc(envelope=1.0, env_radius=1e5, cavity_angle=0.05)
    a, b = infall(P, 5000.0, 0.3), infall(P, 10000.0, 0.3)
    assert abs(math.log2(a / b) - 1.5) < 0.03
    assert abs(infall(P, 10000.0, 0.1) / b - 1) < 0.05


def test_scattering_surface_height():
    """Where starlight at 1.65 um is stopped, 100 au out: 16.2 au in resolved discs (Avenhaus et al. 2018, READ in the notes)."""
    k = sum(dust.small(1.65)[:2]); el = np.linspace(0.02, 0.7, 137)
    for M in (15, 60, 110):
        F = disc_params(M, 60, 0.12, h100=9, flare=1.22, noise_amp=0); c = star_columns(*F, np.geomspace(0.09, 100, 400), math.pi / 2 - el, 1, 2)[-1, :, 0, 0] * k
        z = 100 * math.sin(np.interp(0, -np.log(c + 1e-30), el)); assert 12 < z < 22, (M, z)


def test_opaque_isothermal_disc_shows_its_source_function():
    S = Scene(disc(dust_mearth=300, f_large=0.0), 1.0, 4300, [25.0], scat=False, thermal=False, thin=False); S.thermal = True
    S.T = np.full((2, 2, 1, 1), 30.0)
    I, T = S.render(Camera((25, 0, 500), (25, 0, 0), up=(0, 1, 0), fov=2, width=20, height=20))
    assert abs(I.mean() / (planck(S.nu[0], 30.0)) - 1) < 5e-3


def test_thin_disc_flux_is_mass_times_opacity_from_any_side():
    M = 0.01
    S = Scene(disc(dust_mearth=M), 1.0, 4300, [3000.0], scat=False, thermal=False); S.thermal = True; S.T = np.full((2, 2, 1, 1), 20.0)
    o = S.opt[0]; k = 0.01 * o[0, 0] + 0.99 * o[1, 0]; want = M * MEARTH * 1000 * k * planck(S.nu[0], 20.0) / (3000 * AUCM)**2
    for inc in (0, 70):
        a = math.radians(inc); c = Camera((0, -3000 * math.sin(a), 3000 * math.cos(a)), up=(0, 1, 0) if inc == 0 else (0, 0, 1), fov=12, width=300, height=300)
        I, _ = S.render(c); got = I.sum() * c.scale**2
        assert abs(got / want - 1) < 0.03, (inc, got / want)


def test_star_columns_match_fine_integration():
    F = disc(); r = np.geomspace(0.3, 300, 390); th = np.array([1.3, 1.5, math.pi / 2])
    t = star_columns(*F, r, th, 1, 3); f = star_columns(*F, np.geomspace(0.3, 300, 6000), th, 1, 3)
    assert np.allclose(t[-1, :, 0], f[-1, :, 0], rtol=0.01, atol=1e-9)


@pytest.fixture(scope='module')
def lit(): return Scene(disc(r_in=4.0, gaps=[(30, 6, .3, .05)]), 1.0, 4300, [0.545], thermal=False, packets=800000)


def test_no_light_is_made_or_lost():
    g = Grid(disc(), 80, 48, 1); o = np.array([[0, 2e4, .5], [0, 20, .5]], float)
    _, esc, _ = scatter_mc(g.rho, g.r, g.th, g.ph, o, 200000, 4, 3)
    assert abs(esc - 1) < 0.01


def image_flux(S, a, D=6000.0):
    """Isotropic-equivalent share of the star's light, from three nested images so the small bright rim is resolved."""
    tot, inner = 0.0, None
    for wide in (24.0, 100.0, 660.0):
        n = 300; c = Camera((0, -D * math.sin(a), D * math.cos(a)), fov=2 * math.degrees(math.atan(wide / 2 / D)), width=n, height=n)
        I = S.render(c, 0.2)[0][..., 0]
        if inner:
            m = int(round(n * inner / wide / 2)); I[n // 2 - m:n // 2 + m, n // 2 - m:n // 2 + m] = 0
        tot += I.sum() * c.scale**2 * D**2 / S.star[0]; inner = wide
    return tot


def test_image_light_equals_escaping_photons(lit):
    """Two independent roads to the scattered light in one direction: packets that leave, and the marched image."""
    for inc in (18.2, 45.6, 63.3):
        a = math.radians(inc); flux = image_flux(lit, a); s = lit.sky[0]
        mc = np.interp((math.cos(a) + 1) * 10 - 0.5, np.arange(20), 0.5 * (s + s[::-1])) * 2
        assert abs(flux / mc - 1) < 0.13, (inc, flux, mc)


def test_thin_dust_temperature():
    """In thin dust each grain balances the bare star's light: MC against direct quadrature."""
    g = Grid(disc(dust_mearth=1e-7), 60, 40, 1); T = Thermal(g, 1.0, 5772, packets=300000, rounds=2).T
    lam = np.geomspace(0.12, 3000, 400); nu = C * 1e6 / lam
    rho = g.rho[:, 20, 0]; i = np.argmin(abs(g.r - 10)); rr = math.sqrt(g.r[i] * g.r[i + 1])
    k = np.array([[dust.small(l)[0], dust.large(float(l))[0]] for l in lam]) @ rho[i]
    B = lambda t: abs(np.trapezoid(k * np.array([planck(n, t) for n in nu]), nu))
    want = B(5772) * (RSUN / AU / rr)**2 / 4; lo, hi = 5, 1500
    for _ in range(40):
        m = 0.5 * (lo + hi); lo, hi = (m, hi) if B(m) < want else (lo, m)
    assert abs(T[i, 20] / lo - 1) < 0.04, (T[i, 20], lo)


def test_slab_scattering_formula():
    """Mean intensity in a scattering slab: closed form against a solved integral equation with isotropic scattering."""
    from scipy.special import exp1
    for t, w in ((0.5, .9), (3, .9), (10, .6)):
        n = 400; x = (np.arange(n) + 0.5) * t / n; h = t / n; d = abs(x[:, None] - x[None]); K = 0.5 * exp1(np.maximum(d, 1e-12)) * h
        E = lambda y: y * exp1(max(y, 1e-300)) - math.exp(-y)                 # antiderivative of E1
        np.fill_diagonal(K, E(h / 2) - E(1e-14))
        J = np.linalg.solve(np.eye(n) - w * K, (1 - w) * K.sum(1)); f = np.array([slab_j(a, t, w) for a in x])
        src = lambda j: (1 - w) + w * j; e = np.exp(-x) * h
        assert abs((src(f) * e).sum() / (src(J) * e).sum() - 1) < 0.17, (t, w)          # always 2 to 17 % low: the known cost of the formula
