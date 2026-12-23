"""Pieces every picture shares: eight eye wavelengths slid by g, the galaxy with its clusters, the far background."""
import numpy as np
import observer as O, spectra as S, camera as C, galaxy as G, units as U
from numba import njit, prange

LAM = np.linspace(.40, .70, 8)
def _weights():
    M = np.zeros((3, 8)); x = np.interp(S.UM, LAM, np.arange(8)); i = np.clip(x.astype(int), 0, 6); f = x - i
    for k, w in ((i, 1 - f), (i + 1, f)): np.add.at(M.T, k, S.EYE * w[:, None])
    return M
WEYE = _weights()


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
