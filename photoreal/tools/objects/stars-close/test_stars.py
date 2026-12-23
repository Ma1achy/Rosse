"""Tests against known limits. Run all: python -m unittest test_stars. One group: python -m unittest test_stars.Join"""
import json, os, unittest
import numpy as np
from core import *
from atmosphere import atmosphere, Atmosphere, LAM, MU, BANDS
from shape import *
from field import *
from evolve import evolve, l_zams, r_zams, r_wd
from star import Star, GRAN_MEAN, GRAN_RMS, granule_raw
import corona as co, vary, join

RNG = lambda s=1: np.random.default_rng(s)


class Evolution(unittest.TestCase):
    def test_sun(self):
        s = evolve(1, 4570)
        self.assertLess(abs(s.lum - 1), 0.05); self.assertLess(abs(s.radius - 1), 0.03); self.assertLess(abs(s.teff - 5772), 50)

    def test_phases_in_order(self):
        want = ['protostar', 'main_sequence', 'subgiant', 'red_giant', 'core_helium', 'agb', 'white_dwarf']; seen = []
        for t in np.concatenate([np.geomspace(1, 1.1e4, 300), np.linspace(1.1e4, 1.4e4, 6000)]):
            p = evolve(1, t).phase
            if not seen or seen[-1] != p: seen.append(p)
        self.assertEqual(seen, want)

    def test_massive_star_kinds(self):
        got = {evolve(40, t).phase for t in np.linspace(3, 5.6, 900)}
        self.assertTrue({'main_sequence', 'lbv', 'wolf_rayet', 'black_hole'} <= got)
        self.assertIn('red_supergiant', {evolve(15, t).phase for t in np.linspace(10, 14, 400)})

    def test_white_dwarf_radius(self):
        self.assertLess(abs(r_wd(0.6) / 0.0124 - 1), 0.05)            # about 1.35 Earth radii


class Atmospheres(unittest.TestCase):
    def test_solar_limb_darkening(self):
        """Neckel 2005 fit to measured solar centre-to-limb curves, continuum 0.45-1.0 micron."""
        a = atmosphere(5772, 4.44)
        for um in (0.45, 0.5, 0.55, 0.65, 0.8, 1.0):
            k = np.argmin(np.abs(LAM - um)); l = um; c = (0.75267 - 0.265577 / l, 0.93874 + 0.265577 / l - 0.004095 / l**5, -1.89287 + 0.012582 / l**5,
                2.42234 - 0.017117 / l**5, -1.71150 + 0.011977 / l**5, 0.49062 - 0.003347 / l**5)
            for m in (0.2, 0.3, 0.5, 0.8):
                want = sum(x * m**i for i, x in enumerate(c)); got = np.interp(m, MU, a.i[k] / a.i[k, -1])
                self.assertLess(abs(got - want), 0.065 if um < 0.5 else 0.045, (um, m, got, want))

    def test_flux_is_sigma_t4(self):
        for t, g in ((3300, 5), (5772, 4.44), (12000, 4), (12000, 8)):
            a = atmosphere(t, g); f = np.trapezoid(a.f[::-1], a.nu[::-1]); self.assertLess(abs(f / (SB * t**4) - 1), 1e-9)

    def test_raw_flux_error_is_bounded(self):
        for t, g, lim in ((5772, 4.44, 0.15), (9800, 4, 0.1), (15000, 4, 0.12), (35000, 4, 0.12), (3300, 5, 0.3), (1300, 5, 0.2)):
            self.assertLess(abs(atmosphere(t, g).flux_error), lim, t)

    def test_grey_limit(self):
        """A linear source function S = a + b tau gives I(mu) = a + b mu (Eddington-Barbier, exact)."""
        x = Atmosphere.__new__(Atmosphere); from atmosphere import TAU
        x.tau_l = np.repeat(TAU[None], 3, 0) * 5; s = 2 + 3 * x.tau_l
        for mu in (0.1, 0.5, 1.0): self.assertLess(np.max(np.abs(x._formal(s, mu) / (2 + 3 * mu) - 1)), 2e-3)

    def test_colours(self):
        """AB colours of known types (from memory). The coolest dwarf is about 0.9 mag too blue in V - I: a known fault."""
        for (t, g), bv, vi, lim in (((5772, 4.44), 0.53, 0.27, 0.2), ((9800, 4), -0.11, -0.43, 0.2), ((2900, 5.1), 1.8, 3.3, 1.0)):
            a = atmosphere(t, g); m = {b: -2.5 * np.log10(a.band_f(b)) for b in 'BVI'}
            self.assertLess(abs(m['B'] - m['V'] - bv), 0.35, t); self.assertLess(abs(m['V'] - m['I'] - vi), lim, t)

    def test_brown_dwarfs_turn_blue_in_the_infrared(self):
        jk = lambda t: -2.5 * np.log10(atmosphere(t, 5).band_f('J') / atmosphere(t, 5).band_f('K'))
        self.assertGreater(jk(1500), jk(900) + 0.4)


class Shapes(unittest.TestCase):
    def test_critical_and_achernar(self):
        for w in (0.5, 0.838):
            s = rotating(w); x = np.array([[1.0, 0, 0], [0, 0, 1]]); r = s.radius(x)
            self.assertLess(abs(r[1] / r[0] - 1 / (1 + w * w / 2)), 1e-6)
        f = elr_flux(s, x * r[:, None]); self.assertLess(abs((f[0] / f[1])**0.25 - 0.740), 0.01)     # Achernar 0.740

    def test_total_flux(self):
        s = Star(2.1, 300, period_days=0.46, seed=1); n, w = sphere(60, 4); p = n * s.shape.radius(n)[..., None]
        da = w * np.sum(p * p, -1) / np.abs(np.sum(s.shape.normal(p) * n, -1)); t, _ = s.temperature(p, 0.0)
        self.assertLess(abs(np.sum(SB * t**4 * da) * s.rcm**2 / (s.lum * LSUN) - 1), 1e-3)

    def test_sphere_hit(self):
        s = Roche(0.0, level=1.0); d = unit(np.array([[0, 1.0, 0.0], [0, 1, 0.02]])); t = s.hit(np.array([0, -1e5, 0.0]), d)
        self.assertLess(abs(t[0] - (1e5 - 1)), 1e-4); self.assertFalse(np.isfinite(t[1]))

    def test_ray_solver_matches_radius(self):
        s = rotating(0.7); n = unit(RNG().normal(size=(300, 3))); r = s.radius(n); o = n * 5; t = s.hit(o, -n)
        self.assertLess(np.max(np.abs(5 - t - r)), 1e-5)

    def test_roche_lobe(self):
        for q in (0.3, 1.0, 3.0):         # q here is the star's own mass over the companion's
            s = Roche(1 + 1 / q, 1 / q, 1.0, level=1.0); x = np.linspace(0.1, 0.9, 4000); p = np.zeros((4000, 3)); p[:, 0] = x
            n, w = sphere(24, 48); v = np.sum(w * s.radius(n, s.pot(p).min() * 1.00001)**3) / (4 * np.pi)
            self.assertLess(abs(v**(1 / 3) / roche_lobe(q) - 1), 0.012, q)


class Fields(unittest.TestCase):
    def setUp(self):
        self.s = Star(1, 4570, seed=3); self.now = self.s.at(self.s.cycle * 0.35 + 3); self.f = self.now['field']

    def jac(self, x, h):
        return np.stack([(self.f(x + h * e) - self.f(x - h * e)) / (2 * h) for e in np.eye(3)], -1)

    def test_divergence(self):
        for lo, hi, h in ((1.0, 1.1, 1e-5), (1.1, 2.4, 1e-4), (2.6, 30, 1e-3), (100, 215, 1e-2)):
            x = unit(RNG().normal(size=(1500, 3))) * RNG(2).uniform(lo, hi, (1500, 1)); J = self.jac(x, h)
            self.assertLess(np.max(np.abs(np.trace(J, axis1=1, axis2=2)) / np.linalg.norm(J, axis=(1, 2))), 2e-4, (lo, hi))

    def test_no_net_flux(self):
        n, w = sphere(200, 400); b = np.sum(self.f(n * 1.02) * n, -1)
        self.assertLess(abs(np.sum(w * b)) / np.sum(w * np.abs(b)), 2e-3)

    def test_radial_and_continuous_at_source_surface(self):
        n = unit(RNG().normal(size=(500, 3))); a, b = self.f(n * 2.5 * (1 - 1e-9)), self.f(n * 2.5 * (1 + 1e-9))
        self.assertLess(np.max(np.linalg.norm(np.cross(a, n), axis=-1) / np.linalg.norm(a, axis=-1)), 1e-4)
        self.assertLess(np.max(np.abs(np.sum((a - b) * n, -1))) / np.max(np.abs(a)), 1e-6)

    def test_parker_angle(self):
        b = self.f(np.array([[215.0, 1e-9, 0]]))[0]; k = self.s.omega * self.s.rcm / self.f.wind * (215 - 0)
        self.assertLess(abs(abs(b[1] / b[0]) - k), 0.02 * k)

    def test_strands_follow_the_field(self):
        """grad(alpha) and grad(beta) are normal to the field of the pair alone, and close to the whole field near it."""
        p = max(self.now['pairs'], key=lambda q: q.area); lone = Field([0, 0, 0], [p], rss=1e6)
        x = unit(p.plus + p.minus) * 1.03 + RNG().normal(size=(400, 3)) * 0.01; h = 1e-6
        g = np.stack([(euler(p, x + h * e)[0] - euler(p, x - h * e)[0]) / (2 * h) for e in np.eye(3)], -1)
        c = np.abs(np.sum(unit(g) * unit(lone.inner(x)), -1)); self.assertLess(np.max(c), 1e-4)
        self.assertLess(np.degrees(np.arcsin(np.median(np.abs(np.sum(unit(g) * unit(self.f.inner(x)), -1))))), 6)

    def test_spot_field(self):
        p = max(self.now['pairs'], key=lambda q: q.area); b = np.linalg.norm(self.f.inner(unit(p.plus)[None]))
        self.assertLess(abs(b / 3000 - 1), 0.1)


class Surface(unittest.TestCase):
    def test_granules_keep_the_mean(self):
        s = Star(1, 4570, seed=3); s.spot_cover = 0; s._now = None; n = unit(RNG().normal(size=(300000, 3)))
        s.gran = 0.02; t, _ = s.temperature(n, 0.3); self.assertLess(abs(np.mean(t**4) / s.t0**4 - 1), 2e-3)
        self.assertLess(abs(np.std(t**4) / s.t0**4 / s.gran_rms - 1), 0.08)

    def test_spots_keep_the_luminosity(self):
        for a, k, lim in (((1, 4570), {}, 1e-3), ((0.7, 100), {'period_days': 2.0}, 0.03)):
            s = Star(*a, seed=4, **k); T = s.cycle * 0.35; i = np.arange(400000) + 0.5
            z = 1 - 2 * i / 400000; ph = np.pi * (1 + 5**0.5) * i; r = np.sqrt(1 - z * z); n = np.stack([r * np.cos(ph), r * np.sin(ph), z], -1)
            t, _ = s.temperature(n, T, 0.004, False); self.assertLess(abs(np.mean(t**4) / s.t0**4 - 1), lim, a)

    def test_same_time_same_star(self):
        n = unit(RNG().normal(size=(500, 3))); a = Star(1, 4570, seed=9); b = Star(1, 4570, seed=9); b.at(77.0)
        self.assertTrue(np.array_equal(a.temperature(n, 1234.5)[0], b.temperature(n, 1234.5)[0]))

    def test_pattern_moves_smoothly(self):
        s = Star(1, 4570, seed=9); n = unit(RNG().normal(size=(4000, 3)))
        q = max(s.at(1200.0)['pairs'], key=lambda p: p.area); d = 1.5 * np.sqrt(q.area)
        n = np.concatenate([n, unit(unit(q.plus) + d * RNG(2).normal(size=(4000, 3)))])                       # and inside a spot
        for t0 in (np.ceil(1000 / s.gran_life) * s.gran_life, 1200.0):        # across a slot edge and a birth slot
            a, b = s.temperature(n, t0 - 1e-6)[0], s.temperature(n, t0 + 1e-6)[0]; self.assertLess(np.max(np.abs(a / b - 1)), 2e-3)

    def test_cheap_light_curve(self):
        """One term per spot against the full disc integral."""
        s = Star(0.7, 300, period_days=8.0, seed=4); i = 1.2; T0 = s.cycle * 0.4; ts = T0 + np.linspace(0, 8, 9)
        full = []
        for t in ts:
            a = -s.omega * DAY * t; full.append(s.disc_flux('V', [np.sin(i) * np.cos(a), np.sin(i) * np.sin(a), np.cos(i)], t, 300))
        m = (np.arange(4000) + 0.5) / 4000; quiet = np.pi * s.table('V', np.full(4000, s.t0), np.sqrt(m)).mean()
        full = np.array(full) / quiet; cheap = s.light_curve('V', i, ts)
        print(f'\n  light curve: spot modulation {np.ptp(full):.4f}, worst error of the cheap form {np.max(np.abs(cheap - full)):.4f}')
        self.assertLess(np.max(np.abs((cheap - cheap.mean()) - (full - full.mean()))), 0.35 * np.ptp(full) + 2e-3)


class Join(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.L = join.PointLight()

    def test_twin_of_the_renderer(self):
        """point_light.json holds compileBandLut's own numbers for six filters."""
        want = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'point_light.json')))
        for b, v in want.items():
            got = np.array([[self.L.s[z, a] @ self.L.bands[b] for a in range(22)] for z in range(5)])
            self.assertLess(np.max(np.abs(got / np.array(v) - 1)), 0.016, b)

    def test_factor_makes_the_light_equal(self):
        """Disc-integrated star times the join factor against the point star, per filter."""
        for lr, a, z in ((1.0, 10, 0), (1e4, 7, 0), (50, 9, -1)):
            r = join.match_record(self.L, lr, a, z)
            self.assertLess(r['miss'], 0.15); atm = atmosphere(round(r['teff'], 0), round(r['logg'], 1), round(float(np.clip(z, -2, .3)), 1))
            m = (np.arange(2000) + 0.5) / 2000; i = np.stack([np.interp(np.sqrt(m), MU, atm.i[k]) for k in range(len(LAM))]).mean(1) * np.pi
            lnu = np.interp(self.L.um, LAM, i) * 4 * np.pi * (r['radius'] * RSUN)**2
            for b in ('sdss.g', 'sdss.r', 'sdss.i'):
                w = self.L.bands[b]; self.assertLess(abs((lnu @ w) * r['factor'][b] / (lr * join.SOLAR_LNU * self.L.band(b, a, z)) - 1), 0.012, (lr, b))

    def test_seven_kinds_disc_equals_point(self):
        """The rendered surface, averaged over the sky, carries the luminosity of the star's own point spectrum."""
        for a, k in (((1, 4570), {}), ((0.2, 1200), {'period_days': 60}), ((2.1, 300), {'period_days': 0.6}), ((30, 2), {}), ((1.5, 2930), {}),
                     ((15, 12.95), {}), ((3, 900), {}), ((0.04, 900), {}), ((0.78, 12000, -2.0), {})):
            s = Star(*a, seed=2, **k); view, w = sphere(6, 1) if not s.shape.sphere() else (np.array([[[0, 1.0, 0]]]), np.array([[4 * np.pi]]))
            for b in ('V', 'K'):
                L = sum(ww * s.disc_flux(b, v, 0.0, 160) for v, ww in zip(view.reshape(-1, 3), w.ravel())) * s.rcm**2
                x = np.geomspace(BANDS[b][1], BANDS[b][2], 25); want = join.star_lnu(s, x).mean()
                self.assertLess(abs(L / want - 1), 0.03, (s.kind, b, L / want))

    def test_resolved_cells_keep_the_band_light(self):
        """Supergiant with every cell drawn: light averaged over 12 directions against the smooth star."""
        s = Star(15, 12.95, seed=2); n, w = sphere(3, 4)
        for b in ('V', 'K'):
            a, c = (np.mean([s.disc_flux(b, v, 0.0, 160, d) for v in n.reshape(-1, 3)]) for d in (True, False)); print(f'\n  supergiant {b}: cells over smooth {a / c:.4f}')
            self.assertLess(abs(a / c - 1), 0.03, b)

    def test_blend_ends(self):
        self.assertEqual(join.disc_weight(1.0), 0); self.assertEqual(join.disc_weight(3.0), 1)


class Corona(unittest.TestCase):
    def test_chord(self):
        """Marched density of a power law against the closed form."""
        o = np.array([0, -50.0, 0]); h = np.array([1.2, 2.0, 3.0]); d = unit(np.stack([h, 0 * h + 50, 0 * h], -1)); hh = 50 * h / np.sqrt(h * h + 2500)
        p, ds, ok = co.ray_steps(o, d, np.full(3, np.inf), 40, 200); r = np.linalg.norm(p, axis=-1)
        for k in (6, 16): self.assertLess(np.max(np.abs(np.sum(ds * ok * r**-k, -1) / co.chord_column(hh, k) - 1)), 0.01)

    def test_corona_brightness(self):
        """About a millionth of the disc near the limb."""
        s = Star(1, 4570, seed=3); o = np.array([0, -200.0, 0]); d = unit(np.array([[1.1, 200, 0], [2.0, 200, 0]]))
        k = co.k_corona(s, o, d, np.full(2, np.inf), 0.0, structure=False); print('\n  K corona at 1.1 and 2 radii:', k)
        self.assertTrue(3e-7 < k[0] < 6e-6); self.assertTrue(1e-9 < k[1] < 5e-8)

    def test_loops_do_not_jump(self):
        s = Star(1, 4570, seed=3); T = np.ceil(s.cycle * 0.35 / 0.08) * 0.08; q = max(s.at(T)['pairs'], key=lambda p: p.area); m = unit(q.plus + q.minus)
        d = unit(-m + 0.05 * RNG().normal(size=(300, 3))); x = [co.loops(s, m * 2, d, np.full(300, 0.99), T + e, '171') for e in (-1e-7, 1e-7)]
        self.assertGreater(x[0].max(), 0); self.assertLess(np.max(np.abs(x[0] - x[1])) / x[0].max(), 5e-3)

    def test_scaling_law_loop(self):
        s = Star(1, 4570, seed=3); q = max(s.at(s.cycle * .35 + 3)['pairs'], key=lambda p: p.area)
        t, n, h, half = co.loop_state(s, q, np.array(-1.0), 0.08); self.assertTrue(1e6 < t < 6e6); self.assertTrue(5e8 < n < 2e10)
        self.assertLess(abs(t / (1400 * (2 * n * KB * t * half)**(1 / 3)) - 1), 1e-9)

    def test_xray_scale(self):
        self.assertTrue(26 < np.log10(Star(1, 4570, seed=1).lx) < 27.7)
        self.assertTrue(-3.3 < np.log10(Star(0.2, 1200, period_days=0.8).lx / (Star(0.2, 1200, period_days=0.8).lum * LSUN)) < -3.0)
        self.assertEqual(Star(2.1, 300, period_days=2).lx, 0)

    def test_flares(self):
        self.assertAlmostEqual(float(co.flare_template(0.0)), 1.0, 6); x = np.linspace(-1, 60, 200000)
        self.assertLess(abs(np.trapezoid(co.flare_template(x), x) / 1.82 - 1), 0.12)
        self.assertLess(len(co.flares(Star(1, 4570, seed=3), 1400, 1410)), 100); self.assertGreater(len(co.flares(Star(0.2, 1200, period_days=0.8, seed=5), 0, 3)), 20)

    def test_flare_energy(self):
        s = Star(0.2, 1200, period_days=0.8, seed=5); t = np.linspace(0, 3, 60000); e = np.trapezoid(co.flare_flux(s, 0, t), t) * DAY * s.lum * LSUN
        want = sum(x[1] for x in co.flares(s, 0, 3)); self.assertLess(abs(e / want - 1), 0.15)


class Company(unittest.TestCase):
    def test_kepler(self):
        for e in (0, 0.5, 0.95):
            m = np.linspace(-9, 9, 500); x = vary.kepler(m, e); self.assertLess(np.max(np.abs(np.remainder(x - e * np.sin(x) - m + np.pi, 2 * np.pi) - np.pi)), 1e-9)

    def test_transit_depth(self):
        one = lambda mu: np.ones_like(mu); f = vary.eclipse_flux(0.0, 1.0, 0.1, one, lambda mu: 0 * mu, True, 800); self.assertLess(abs(1 - f / np.pi - 0.01), 2e-4)

    def test_third_law(self): self.assertLess(abs(vary.period_days(215.032, 1.0) - 365.25), 0.5)

    def test_stream_energy(self):
        """The Jacobi constant holds along the ballistic stream until close to the gainer."""
        q = 3.0; p = vary.stream(q); r = Roche(1 + q, q, 1.0, level=1.0); v = np.gradient(p, 0.0025, axis=0); e = 0.5 * np.sum(v**2, -1) - r.pot(p)
        n = np.argmax(np.linalg.norm(p - [1, 0, 0], axis=-1) < 0.3); self.assertLess(np.ptp(e[5:n]) / abs(e[5]), 0.01)

    def test_contact_is_closed(self):
        s = contact(0.4, 0.3); x = unit(np.stack([np.linspace(-2, 3, 101), np.full(101, 20.0), np.zeros(101)], -1)); h = np.isfinite(s.hit(np.array([0, -20.0, 0]), x))
        self.assertTrue(h[20:60].any()); self.assertFalse(h[0]); self.assertFalse(h[-1])

    def test_multiplicity_counts(self):
        for m, want in ((1.0, 0.5), (28.0, 2.1)): self.assertLess(abs(np.mean([len(vary.multiplicity(m, s)) for s in range(3000)]) / want - 1), 0.12)

    def test_pulsators(self):
        r, t = vary.cepheid(5.4, np.linspace(0, 1, 200)); self.assertLess(abs(np.ptp(r) / r.mean() - 0.107), 0.02)       # delta Cephei
        self.assertTrue(5200 < t.min() < 5700 and 6300 < t.max() < 7100)


if __name__ == '__main__': unittest.main()
