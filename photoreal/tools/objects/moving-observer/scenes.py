"""Pieces every picture shares: eight eye wavelengths slid by g, the galaxy with its clusters, the far background."""
import numpy as np
import observer as O, spectra as S, camera as C, galaxy as G, units as U
from numba import njit, prange

LAM = np.linspace(.40, .70, 8)
def weights(lam):
    n = len(lam); M = np.zeros((3, n)); x = np.interp(S.UM, lam, np.arange(n)); i = np.clip(x.astype(int), 0, n - 2); f = x - i
    for k, w in ((i, 1 - f), (i + 1, f)): np.add.at(M.T, k, S.EYE * w[:, None])
    return M
WEYE = weights(LAM)


def lines_xyz(L, um, gc, gain):
    """Lines: integrated light goes as gain * gc (= g^4 with everything on), the place as lambda / gc."""
    return sum((L[:, k] * gain * gc)[:, None] * U.cie(um[k] / gc) * 683e-3 for k in range(len(um)))


def galaxy_view(gal, eye, beta, cam, ss=1, sw=O.Switches(), points=None, step=1., place=None):
    """What the camera sees of a galaxy at rest: the event decides, so the view is the still view from `eye`, boosted.
    Each ray is marched only at the rest wavelengths its own g will slide into the eye: three (here eight) channels, any speed."""
    acc = np.zeros((cam.h * cam.w, 3))
    for k in range(ss):
        d, _ = cam.grid(1, ((k + .5) / ss, ((k * .618) % 1 + .5 / ss) % 1)); n, gc, gain, g = O.see(d.reshape(-1, 3), beta, sw)
        I, L, _ = G.look(gal, eye, n, LAM[None] * gc[:, None], px=cam.pix * .7, seed=k, step=step); acc += ((I * gain[:, None]) @ WEYE.T + lines_xyz(L, G.LINES[:, 0], gc, gain) + (gain / gc**3)[:, None] * S.blackbody(S.T_CMB * gc)) / ss
    img = acc.reshape(cam.h, cam.w, 3)
    if points is not None:
        P, L, T = points; tau, r = G.veil(gal, eye, P, cam.pix); add_points(img, cam, (P - eye) / r[:, None], lambda gc: G.point_light(L, T, gc) / (r**2)[:, None], beta, sw, tau)
    return img


def add_points(img, cam, n, light, beta, sw=O.Switches(), tau=None, sig=.55, cap=None):
    """Points by the same rule: gain * mu, mu = solid angle seen over solid angle on the star's sky = 1/(g of the drawn map)^2."""
    d, ga = O.to_ship(n, np.asarray(beta, float) * sw.aberration); g = O.to_ship(n, beta)[1]; gc = g**sw.colour; gain = g**(4 * sw.beaming) / gc; x, y = cam.project(d); ok = (x > -4) & (x < cam.w + 4) & (y > -4) & (y < cam.h + 4)
    c = light(gc) * (gain / gc**3 / ga**2)[:, None]                          # light() is already a slid spectrum: it holds gc^3
    if tau is not None: c = c * np.exp(-tau[:, None] * S.absorption(np.array([.60, .55, .45])[None] * gc[:, None]))
    if cap is not None: c = np.minimum(c, cap)
    x, y, c = x[ok], y[ok], c[ok]; C.splat(img, x, y, c / cam.omega(x, y)[:, None], sig)


class Field:
    """Far galaxies behind everything: small tilted discs and balls at their own redshifts, so expansion and flight multiply."""
    def __init__(self, n=5200, seed=6, near=170):
        g = np.random.default_rng(seed); z = .012 + 1.4 * g.random(n)**.75; z[:near] = 10**g.uniform(-3.9, -2.4, near)   # a loose group of neighbours, .5 to 17 Mpc
        self.z = z; dm = 4283 * (z - .2325 * z**2 + .035 * z**3); self.n = O.unit(g.normal(size=(n, 3))); L = 10**np.minimum(4.0 + g.normal(-.35, .45, n), 5.0); L[:near] *= .12; old = g.random(n) < .38
        self.re = np.where(old, 3.2, 4.6) * (L / 1e4)**.45 * (1 + z) / (dm * 1e3); self.q = np.where(old, g.uniform(.55, 1, n), np.sqrt(.03 + .97 * g.random(n)**2)); self.pa = g.uniform(0, np.pi, n); self.old = old; self.dl = dm * (1 + z); self.L = L
        s = S.seds(); self.um = s['um']; self.sed = [S.stars_of(10.), .45 * S.stars_of(9.) + .3 * S.stars_of(8.) + .25 * S.stars_of(7.2)]

    def draw(self, img, cam, beta, sw=O.Switches()):
        d, ga = O.to_ship(self.n, np.asarray(beta, float) * sw.aberration); x, y = cam.project(d); g = O.to_ship(self.n, beta)[1]; gc = g**sw.colour; gain = g**(4 * sw.beaming) / gc
        for i in np.nonzero((x > -90) & (x < cam.w + 90) & (y > -90) & (y < cam.h + 90))[0]:
            lam = S.UM * gc[i] / (1 + self.z[i]); F = (1 + self.z[i]) * S.loglog(lam, self.um, self.sed[0 if self.old[i] else 1]) * self.L[i] / self.dl[i]**2; c = S.eye(F) * gain[i] / ga[i]**2 / float(cam.omega(x[i], y[i])); r = max(self.re[i] / ga[i] / cam.pix / 1.68, .28)
            m = int(min(16 * r + 6, 260)); X, Y = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1)); ix, iy = int(np.floor(x[i])), int(np.floor(y[i])); u, v = X + ix + .5 - x[i], Y + iy + .5 - y[i]; cs, sn = np.cos(self.pa[i]), np.sin(self.pa[i]); p, t = u * cs + v * sn, (v * cs - u * sn) / self.q[i]
            k = np.sqrt(p * p + t * t + .35 / self.q[i]) / r; w = np.exp(-7.67 * k**.25 * .55) if self.old[i] else np.exp(-k) + .9 * np.exp(-6 * k); w = np.maximum(w - w[0].max(), 0); w /= w.sum(); a, b, e, f = max(iy - m, 0), min(iy + m + 1, cam.h), max(ix - m, 0), min(ix + m + 1, cam.w)
            if a < b and e < f: img[a:b, e:f] += w[a - iy + m:b - iy + m, e - ix + m:f - ix + m, None] * c
        return img
