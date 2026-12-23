"""python -m unittest discover -s tests   (from this folder)"""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import observer as O, spectra as S, warp as W
import rays as K, units as U
rng = np.random.default_rng(1); D = O.unit(rng.normal(size=(4000, 3)))
SPEEDS = (.1, .5, .9, .99, .9999)


def sphere(n=400):  # Gauss x uniform rule on the sphere
    x, w = np.polynomial.legendre.leggauss(n); p = (np.arange(64) + .5) * 2 * np.pi / 64; s = np.sqrt(1 - x * x)
    return np.stack([np.outer(x, 0 * p + 1), np.outer(s, np.cos(p)), np.outer(s, np.sin(p))], -1), w[:, None] * 2 * np.pi / 64 + 0 * p


class Flat(unittest.TestCase):
    def test_textbook(self):
        for b in SPEEDS:
            ga = 1 / np.sqrt(1 - b * b); n, g = O.to_stars(D, [b, 0, 0]); mu, m = n[:, 0], D[:, 0]
            np.testing.assert_allclose(m, (mu + b) / (1 + b * mu), atol=1e-9); np.testing.assert_allclose(g, ga * (1 + b * mu), rtol=1e-7)
            np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1, atol=1e-8)
            self.assertAlmostEqual(O.to_stars(np.array([1., 0, 0]), [b, 0, 0])[1] * np.sqrt((1 - b) / (1 + b)), 1, 9)

    def test_round_trip_and_four_vector(self):
        for _ in range(20):
            b = O.unit(rng.normal(size=3)) * rng.uniform(0, .999); n, g = O.to_stars(D, b); d, q = O.to_ship(n, b)
            np.testing.assert_allclose(d, D, atol=1e-9); np.testing.assert_allclose(g, q, rtol=1e-9); np.testing.assert_allclose(g, O.gamma(b) * (1 + n @ b), rtol=1e-8)

    def test_solid_angle(self):
        """The map's own stretch is 1/g^2, so mu needs no separate rule."""
        e = 1e-5
        for b in (.5, .9, .99):
            for d in D[:20]:
                a = O.unit(np.cross(d, [.3, .5, .8])); c = np.cross(d, a); P = O.unit(np.stack([d, d + e * a, d + e * c])); n, g = O.to_stars(P, [b, 0, 0])
                area = np.linalg.norm(np.cross(n[1] - n[0], n[2] - n[0])) / e**2; self.assertAlmostEqual(area / g[0]**2, 1, 3)

    def test_energy_of_a_uniform_sky(self):
        """Mean g^4 over the ship's sky = gamma^2 (1 + beta^2/3), the energy density of a boosted uniform bath."""
        d, w = sphere()
        for b in (.1, .5, .9, .99): self.assertAlmostEqual(np.sum(O.to_stars(d, [b, 0, 0])[1]**4 * w) / (4 * np.pi) * (1 - b * b) / (1 + b * b / 3), 1, 7)

    def test_two_boosts_make_one_plus_a_turn(self):
        u, v = np.array([.6, .1, 0]), np.array([.2, .7, .1]); n, g1 = O.to_stars(D, v); n, g2 = O.to_stars(n, u); m, g = O.to_stars(D, O.add(u, v))
        c = np.linalg.lstsq(m, n, rcond=None)[0]; w = O.add(u, v); np.testing.assert_allclose(g1 * g2, O.gamma(w) * (1 + n @ w), rtol=1e-9)
        self.assertGreater(abs(c - np.eye(3)).max(), 1e-3)

    def test_switches(self):
        b = [.8, 0, 0]; n, gc, gain, g = O.see(D, b); np.testing.assert_allclose(gain, g**3); np.testing.assert_allclose(gc, g)
        n, gc, gain, g = O.see(D, b, O.Switches(colour=0)); np.testing.assert_allclose(gain, g**4); self.assertTrue((gc == 1).all())
        n, gc, gain, g = O.see(D, b, O.Switches(beaming=0)); np.testing.assert_allclose(gain * g, 1)           # total light kept
        n, gc, gain, g = O.see(D, b, O.Switches(aberration=0)); np.testing.assert_allclose(n, D, atol=1e-12); np.testing.assert_allclose(g, O.gamma(b) * (1 + .8 * D[:, 0]))
        n, gc, gain, g = O.see(D, b, O.Switches(0, 0, 0)); self.assertTrue(np.allclose(n, D) and np.allclose(gain, 1))
        a, c = O.see(D, b), O.see(D, b, O.Switches(1 - 1e-7, 1 - 1e-7, 1 - 1e-7)); np.testing.assert_allclose(a[2], c[2], rtol=1e-5)

    def test_rocket(self):
        t, x, v, g = O.rocket(3., .7); self.assertAlmostEqual((x + 1 / .7)**2 - t * t, 1 / .49, 9); self.assertAlmostEqual(g, 1 / np.sqrt(1 - v * v), 9)


class Delay(unittest.TestCase):
    def test_uniform(self):
        v = np.array([.7, .3, 0]); x0 = np.array([1., 2, 3]); x = np.zeros(3)
        for t in (-5., 0., 9.): self.assertAlmostEqual(O.emission_time(t, x, lambda s: x0 + v * np.asarray(s)[..., None], it=400).item(), O.emission_time_uniform(x0, v, np.array(t), x).item(), 9)

    def test_moving_ball_looks_round(self):
        """Penrose: a ball passing at any speed has a circular outline. Built from delay and contraction alone."""
        b = .9; ga = 1 / np.sqrt(1 - b * b); p = O.unit(rng.normal(size=(60000, 3))); c = np.array([.4, 3., 0])
        x0 = p * [1 / ga, 1, 1] + c; te = O.emission_time_uniform(x0, np.array([b, 0, 0]), np.zeros(len(p)), np.zeros(3)); q = x0 + np.outer(te, [b, 0, 0]); q = O.unit(q)
        a = O.unit(q.mean(0))                             # find the axis of the bounding cone, then compare its angle all round
        for _ in range(4000): f = q[np.argmin(q @ a)]; a = O.unit(a + .002 * (f - a * (f @ a)))
        e1 = O.unit(np.cross(a, [0, 0, 1])); e2 = np.cross(a, e1); ph = np.arctan2(q @ e2, q @ e1); an = np.arccos(q @ a)
        rim = [an[(ph > h) & (ph < h + .4)].max() for h in np.arange(-3.1, 2.7, .4)]; self.assertLess(np.ptp(rim) / np.mean(rim), .012)

    def test_same_picture_either_way(self):
        """Ship moving past a ball at rest, or the ball moving past the ship: the same directions."""
        b = np.array([.8, 0, 0]); ga = O.gamma(b); p = O.unit(rng.normal(size=(500, 3))) + [2., 3, 1]    # rest frame of the balls; ship passes the origin at t = 0
        d1, _ = O.to_ship(O.unit(p), b); x0 = p / [ga, 1, 1]; te = O.emission_time_uniform(x0, -b, np.zeros(500), np.zeros(3)); np.testing.assert_allclose(O.unit(x0 - np.outer(te, b)), d1, atol=1e-10)


class Drawing(unittest.TestCase):
    def test_star_mesh_agrees_with_exact_places(self):
        """Stars found through the mesh of a direction map: same places and light as the closed form (flat space, 0.8 c)."""
        import sky as K, camera as C
        s = K.Sky.__new__(K.Sky); n = 3000; s.n = D[np.arange(n)]; s.T = np.full(n, 6000.); s.av = np.zeros(n); s.disc = np.full(n, 1e-15); s._bins(); cam = C.Camera([1, .3, .2], fov=90, w=640, h=360); b = np.array([.8, 0, 0]); X, Y = np.meshgrid(np.arange(0, 641, 4), np.arange(0, 361, 4)); Q, g = O.to_stars(cam.rays(X, Y)[0], b)
        a, c = np.zeros((360, 640, 3)), np.zeros((360, 640, 3)); s.stars_flat(a, cam, b); s.stars_mesh(c, cam, Q, g, np.ones(g.shape, bool), 4); self.assertAlmostEqual(a.sum() / c.sum(), 1, 1); self.assertLess(np.abs(a - c).sum() / a.sum(), .06)


class Light(unittest.TestCase):
    def test_blackbody_slides_to_blackbody(self):
        for T in (2.7255, 300., 5772., 3e4):
            for g in (.2, 1.7, 14., 2000.): np.testing.assert_allclose(g**3 * U.planck_nu(S.nu(S.UM) / g, T), U.planck_nu(S.nu(S.UM), g * T), rtol=1e-9)
        np.testing.assert_allclose(S.blackbody(5772.), S.eye(U.planck_nu(S.nu(S.UM), 5772.)), rtol=1e-4)
        self.assertAlmostEqual(S.blackbody(5772.)[1] / 1.86e9, 1, 1)

    def test_line_carries_g4(self):
        """A narrow line put through the continuum rule gives g^4 in total."""
        w = np.linspace(.6, .7, 200001); I = np.exp(-.5 * ((w - .6563) / 2e-4)**2); n = S.nu(w)
        for g in (.95, 1.1): self.assertAlmostEqual(-np.trapezoid(g**3 * I, n * g) / (-np.trapezoid(I, n)) / g**4, 1, 9)

    def test_bands(self):
        B = S.Bands(.1, 1000, 4); v = B.sample(S.seds()['um'], S.stars_of(9.6)); x = B.see(v, 1.); f = S.eye(S.loglog(S.UM, S.seds()['um'], S.stars_of(9.6)))
        np.testing.assert_allclose(x, f, rtol=.08); np.testing.assert_allclose(B.matrix(1.3) @ v, B.see(v, 1.3), rtol=.05)


    def test_table_units(self):
        """Dust glow per 1e6 solar luminosities really carries that much power (the table is on the stellar flux scale)."""
        s = S.seds(); F = s['dust'][3, 3]; self.assertAlmostEqual(-np.trapezoid(F, S.nu(s['um'])) * 4 * np.pi * (3.0857e24)**2 / 3.828e39, 1, 1)


class Hole(unittest.TestCase):
    def test_hover_shifts_the_whole_sky_alike(self):
        for r in (2.2, 3., 6., 50.):
            d, g, dark = O.hole_map(D[:400], r, np.pi / 2, 0., O.velocity('hover', r, np.pi / 2, 0.)); np.testing.assert_allclose(g[~dark], 1 / np.sqrt(1 - 2 / r), rtol=1e-10)

    def test_hover_beside_a_spinning_hole_is_also_uniform(self):
        """Even with spin, a camera over the same stars sees ONE shift: the light's energy is conserved and so is the camera's clock rate."""
        r, a = 4., .9; g = O.hole_map(D[:400], r, np.pi / 2, a, O.velocity('hover', r, np.pi / 2, a))[1]; np.testing.assert_allclose(g, 1 / np.sqrt(1 - 2 / r), rtol=1e-9)

    def test_carried_round_sees_two_sides(self):
        """Carried round with space: g = (1 - w lam)/N, so light with and against the spin differs; without spin it does not."""
        r, a = 3., .95; N, w, R = O.zamo(r, np.pi / 2, a); E = np.array([[0, 0, 1.], [0, 0, -1.]])
        g = O.hole_camera(E, r, np.pi / 2, a, np.zeros(3))['energy']; lam = np.array([-R / (N - w * R), R / (N + w * R)])
        np.testing.assert_allclose(g, (1 - w * lam) / N, rtol=1e-10); self.assertGreater(g[0] / g[1], 1.5)
        np.testing.assert_allclose(O.hole_camera(E, r, np.pi / 2, 0., np.zeros(3))['energy'], 1 / np.sqrt(1 - 2 / r))

    def test_passing_light_keeps_its_frequency(self):
        """Far static source, far static camera, any path past the hole: both ends measure the same conserved energy."""
        for a in (0., .998):
            r = 1e7; b = np.array([7.5, 9, 30, -7.5, -40])  # outside the shadow on both sides at any spin
            d = np.stack([-np.sqrt(1 - (b / r)**2), 0 * b, b / r], -1)
            q, g, dark = O.hole_map(d, r, np.pi / 2, a, O.velocity('hover', r, np.pi / 2, a)); self.assertFalse(dark.any()); np.testing.assert_allclose(g, 1, atol=2e-7)

    def test_fall(self):
        """Dropped from far away: light from straight behind is reddened by 1/(1 + sqrt(2/r)), 1/2 at the horizon."""
        for r in (2.0001, 6., 30.):
            v = O.velocity('fall', r, np.pi / 2, 0.); self.assertAlmostEqual(-v[0], np.sqrt(2 / r), 12); g = O.hole_camera(np.array([[1., 0, 0]]), r, np.pi / 2, 0., v)['energy'][0]; self.assertAlmostEqual(g, 1 / (1 + np.sqrt(2 / r)), 9)

    def test_orbit(self):
        """Circular orbit, Schwarzschild: light with no angular momentum has g = 1/sqrt(1 - 3/r); speed sqrt(1/(r-2)). Kerr: against u.k."""
        r = 6.; v = O.velocity('orbit', r, np.pi / 2, 0.); self.assertAlmostEqual(v[2], np.sqrt(1 / (r - 2)), 12); self.assertAlmostEqual(O.sky_g('orbit', r, np.pi / 2, 0., 0.), 1 / np.sqrt(1 - 3 / r), 12)
        a, r = .9, 3.; cam = O.hole_camera(D[:200], r, np.pi / 2, a, O.velocity('orbit', r, np.pi / 2, a)); om = 1 / (r**1.5 + a)
        ut = 1 / np.sqrt(1 - 2 / r + 4 * a * om / r - (r * r + a * a + 2 * a * a / r) * om**2); np.testing.assert_allclose(cam['energy'], ut * (1 - om * cam['lam']), rtol=1e-9); np.testing.assert_allclose(cam['energy'], O.sky_g('orbit', r, np.pi / 2, a, cam['lam']), rtol=1e-9)

    def test_agrees_with_camera_local(self):
        x, y = K.camera_local(D[:50], 8., 1.1, .7, .3), O.hole_camera(D[:50], 8., 1.1, .7, np.array([0, 0, .3])); [np.testing.assert_allclose(x[k], y[k], atol=1e-10) for k in ('energy', 'lam', 'eta', 'du')]

    def test_everything_at_once(self):
        """Moving camera, moving source and expansion multiply, in any order."""
        n = O.unit([1., 2, 2]); g = O.g_flat(n, [.5, 0, 0], [0, .3, .1]) * O.expansion(1.); self.assertAlmostEqual(g, O.to_ship(n, [.5, 0, 0])[1] / O.to_ship(n, [0, .3, .1])[1] / 2, 12)


class Warp(unittest.TestCase):
    def test_no_speed_no_change(self):
        q, g, b = W.view(D[:200], W.steady(0.)); np.testing.assert_allclose(q, D[:200], atol=1e-12); np.testing.assert_allclose(g, 1)

    def test_shift_law_and_side_light(self):
        for v in (.5, 1.5, 4.):
            q, g, b = W.view(D[:600], W.steady(v)); np.testing.assert_allclose(g[~b], 1 + v * q[~b, 0], atol=2e-5 * (1 + v)); s = W.view(np.array([[0., 1, 0]]), W.steady(v)); np.testing.assert_allclose(s[0][0], [0, 1, 0], atol=1e-12); self.assertAlmostEqual(s[1][0], 1, 10)

    def test_head_on(self):
        for v in (.5, 2., 10.): self.assertAlmostEqual(W.view(np.array([[1., 0, 0]]), W.steady(v))[1][0], 1 + v, 5)

    def test_cap(self):
        for v in (1.5, 3.):
            a, sky, g, b = W.bridge_table(W.steady(v), n=720); self.assertTrue(b[-1]); self.assertLess(sky[~b].max(), np.arccos(-1 / v) + 1e-6); self.assertGreater(sky[~b].max(), np.arccos(-1 / v) - .02)
        self.assertFalse(W.bridge_table(W.steady(.9), n=90)[3].any())

    def test_camera_outside(self):
        """Beside the line, any speed: 1 + v cos(theta) here = (1 + v cos(theta_sky)) / g, also for the image that runs backwards in the dark."""
        for v in (.7, 2.):
            a = np.radians(np.linspace(-80, 60, 90)); d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); q, g, b = W.view(d, W.steady(v), s=6., t=2.6, x=[0., 3., 0.]); np.testing.assert_allclose((1 + v * q[~b, 0]), g[~b] * (1 + v * d[~b, 0]), atol=2e-4)

    def test_change_of_mode_has_no_jump(self):
        """Rocket at rest and bubble at rest are the same picture; so are a bubble just raised and none at all."""
        q, g, b = W.view(D[:300], W.ramp(lambda t: 1e-6 * max(t, 0), -30, 30), t=10.); np.testing.assert_allclose(q, D[:300], atol=3e-5); np.testing.assert_allclose(g, 1, atol=3e-5)

    def test_wall_does_not_matter_for_the_shift(self):
        q, g, b = W.view(D[:200], W.steady(2.), s=20.); np.testing.assert_allclose(g[~b], 1 + 2 * q[~b, 0], atol=1e-3)


if __name__ == '__main__': unittest.main()
