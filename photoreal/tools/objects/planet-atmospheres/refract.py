"""Bent rays: the low star, the green flash, the ring in transit and eclipse.
EXACT for a round, still atmosphere: n r sin(angle) is constant along a ray (Bouguer), integrated by quadrature."""
import numpy as np
from numba import njit, prange
from optics import *
from worlds import layers, _profile

class Bend:
    """Refractive index and extinction profiles on a fine height grid. warm: (excess K, depth m) of a hot skin of air over the sea,
    or an inversion as (negative K, thickness m, height m)."""
    def __init__(self, world, lam, warm=None):
        z, p, T, n = _profile(0, world); zz = np.concatenate([np.linspace(0, 60, 1201)[:-1], np.geomspace(60, world.top, 1400)]); T2 = np.interp(zz, z, T); P = np.exp(np.interp(zz, z, np.log(p)))
        if warm is not None: T2 = T2 + (warm[0] * np.exp(-zz / warm[1]) if len(warm) == 2 else -warm[0] / (1 + np.exp(-(zz - warm[2]) / warm[1])) * np.exp(-np.maximum(zz - warm[2], 0) / 600.))
        self.z = zz; self.R = world.radius; self.N = refractivity(world.mix, lam) * (P / (KB * T2)) / LOSCHMIDT
        L = layers(world, lam); mid = .5 * (L.r[1:] + L.r[:-1]) - world.radius; self.ext = np.exp(np.interp(zz, mid, np.log(L.ext)))
    def ray(self, height, el):
        """Follow rays up from `height` at apparent elevations el (rad). Returns total bend (rad), optical depth, whether the ground is hit."""
        return _rays(self.R + self.z, self.N, self.ext, self.R + height, np.atleast_1d(np.asarray(el, float)))
    def limb(self, b):
        """Rays that cross the whole atmosphere with impact parameter b (m, from the centre): bend and optical depth; ground hits give inf."""
        r = self.R + self.z; nr = (1 + self.N) * r; out = np.empty((2, len(b)))
        for i, q in enumerate(b):
            ok = np.nonzero(nr >= q)[0]
            if q <= nr[0] or not len(ok): out[:, i] = (0, 0) if q > r[-1] else (np.nan, np.inf); continue
            r0 = np.interp(q, nr, r); t, e, h = _rays(r, self.N, self.ext, r0 + 1e-3, np.array([0.])); out[:, i] = 2 * t[0], 2 * e[0]
        return out

@njit(cache=True, parallel=True)
def _rays(r, N, ext, r0, el):
    """Step in arc length with the ray equation in polar form; short steps low down where the index changes fast."""
    out = np.zeros((3, el.size)); K = r.size
    for q in prange(el.size):
        R, a = r0, el[q]; tau = 0.; turned = 0.; k = min(max(np.searchsorted(r, R) - 1, 0), K - 2)
        for it in range(400000):
            while k < K - 2 and R > r[k + 1]: k += 1
            while k > 0 and R < r[k]: k -= 1
            g = (N[k + 1] - N[k]) / (r[k + 1] - r[k]); f = (R - r[k]) / (r[k + 1] - r[k]); n = 1 + N[k] + f * (N[k + 1] - N[k]); h = max(1.5, .012 * (R - r[0])) if R - r[0] > 80 else 1.5 + abs(R - r[0]) * .02
            h = min(h / max(abs(np.sin(a)), 2e-3), 6000. if R - r[0] > 80 else 250.)
            # da/ds = cos(a)/R + (dn/dr) cos(a)/n : the first term is geometry, the second the bend
            k1 = np.cos(a) * (1 / R + g / n); am = a + .5 * h * k1; Rm = R + .5 * h * np.sin(a); c = np.cos(am); a += h * c * (1 / Rm + g / n); R += h * np.sin(am) + .5 * h * h * c * c / Rm * 0; turned -= h * c * g / n; tau += h * (ext[k] + f * (ext[k + 1] - ext[k]))
            if R <= r[0]: out[2, q] = 1; break
            if R >= r[-1]: break
        out[0, q] = turned; out[1, q] = tau
    return out[0], out[1], out[2]

def low_star(world, height=12., warm=None, centre=0., px=900, half=.5, lams=LAM, star_radius=.2666, tilt=0.):
    """Picture of the star near the horizon, elevation of its true centre `centre` (degrees). Rows are apparent elevation."""
    el = np.radians(tilt + np.linspace(half, -half * .35, int(px * .675))); az = np.radians(np.linspace(-half, half, px)); img = np.zeros((len(el), px, len(lams))); E = world.irradiance(np.array(lams)); fine = el
    for k, lam in enumerate(lams):
        b, t, hit = Bend(world, lam, warm).ray(height, fine); true = el - b; x = np.hypot(az[None] , (true - np.radians(centre))[:, None]) / np.radians(star_radius); mu = np.sqrt(np.maximum(1 - x * x, 0)); u = .93 - .55 * (lam - .39) / .31
        I = np.where(x < 1, 1 - u + u * mu, 0) / (1 - u / 3) * E[k] / (np.pi * np.radians(star_radius)**2); img[..., k] = I * (np.exp(-t) * (1 - hit))[:, None]
    return img, el, az

def refraction_table(world, lam=.55, height=0., el=(0., 5., 10., 45.)):
    return np.degrees(Bend(world, lam).ray(height, np.radians(np.array(el) + 1e-6))[0]) * 60
