"""Marched cloud scenes near the ground, in cloud and from low orbit: clouds.py for the clouds, cheap.py for all the air and colour.
Air between the eye and each sample comes from a small table of (elevation, azimuth, distance), the same table a GPU would keep."""
import numpy as np
from scipy.ndimage import map_coordinates
import worlds
from cheap import Sky
from optics import *
import clouds as C
R = 6.371e6

def star(el, az=0.):
    el, az = np.radians(el), np.radians(az); return np.array([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)])
def rays(W, H, fov, pitch, yaw=0., ss=1):
    """fov across the width (degrees); y is forward at yaw 0, z up."""
    f = np.tan(np.radians(fov) / 2); X, Y = np.meshgrid((np.arange(W * ss) + .5) / (W * ss) * 2 - 1, 1 - (np.arange(H * ss) + .5) / (H * ss) * 2); p, q = np.radians(pitch), np.radians(yaw)
    d = np.stack([X * f, np.cos(p) - Y * f * H / W * np.sin(p), np.sin(p) + Y * f * H / W * np.cos(p)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return np.stack([d[..., 0] * np.cos(q) + d[..., 1] * np.sin(q), -d[..., 0] * np.sin(q) + d[..., 1] * np.cos(q), d[..., 2]], -1)

class Aerial:
    """In-scattered light and transmittance from the eye to any distance."""
    N = (72, 20, 26)
    def span(self, el):
        """Distances at which a ray at this elevation enters the air and leaves it (or meets the ground)."""
        r = R + self.eye; b = r * np.sin(el); q = self.top**2 - r * r + b * b; g = R * R - r * r + b * b; hit = (b < 0) & (g > 0); t1 = np.where(hit, -b - np.sqrt(np.maximum(g, 0)), -b + np.sqrt(np.maximum(q, 0))); t0 = np.maximum(-b - np.sqrt(np.maximum(q, 0)), 0) if r > self.top else 0 * b
        return np.where(q > 0, t0, 0), np.where(q > 0, np.maximum(t1, t0 + 1), 1), hit
    def __init__(self, sky, eye, s):
        ne, na, nd = self.N; self.eye = eye; self.top = sky.r[-1]; self.dip = -np.arccos(min(R / (R + eye), 1.)); q = np.linspace(-1, 1, ne); el = self.dip + np.where(q < 0, -(np.pi / 2 + self.dip) * q**2 - 1e-4, (np.pi / 2 - self.dip) * q**2 + 1e-4)
        az = np.linspace(0, 1, na)**1.5 * np.pi; saz = np.arctan2(s[0], s[1]); self.saz = saz
        E_, A_ = np.meshgrid(el, az, indexing='ij'); d = np.stack([np.cos(E_) * np.sin(A_ + saz), np.cos(E_) * np.cos(A_ + saz), np.sin(E_)], -1).reshape(-1, 3); o = np.array([0, 0, R + eye]); L0, T0 = sky.radiance(o, d, s, ground=False)
        self.L = np.zeros((nd, ne, na)); self.T = np.ones((nd, ne, na)); t0, t1, _ = self.span(E_.ravel())
        for k in range(1, nd):
            f = k / (nd - 1)
            if k == nd - 1: self.L[k] = L0.reshape(ne, na); self.T[k] = T0.reshape(ne, na); break
            D = t0 + (t1 - t0) * (1 - (1 - f)**2 if eye > 3e4 else f**3); L1, T1 = sky.radiance(o + d * D[:, None], d, s, ground=False); t = np.clip(T0 / np.maximum(T1, 1e-30), 0, 1); self.L[k] = np.maximum(L0 - t * L1, 0).reshape(ne, na); self.T[k] = t.reshape(ne, na)
        self.full = L0.reshape(ne, na)
    def coords(self, d):
        el = np.arcsin(np.clip(d[:, 2], -1, 1)); x = el - self.dip; q = np.where(x < 0, -np.sqrt(np.maximum(-x, 0) / (np.pi / 2 + self.dip)), np.sqrt(np.maximum(x, 0) / (np.pi / 2 - self.dip)))
        # never blend across the horizon
        n = self.N[0]; i = (q + 1) / 2 * (n - 1); i = np.where(x < 0, np.minimum(i, n // 2 - 1), np.maximum(i, n // 2)); az = np.abs((np.arctan2(d[:, 0], d[:, 1]) - self.saz + np.pi) % (2 * np.pi) - np.pi); return i, (az / np.pi)**(1 / 1.5) * (self.N[1] - 1)
    def sky(self, c): return map_coordinates(self.full, c, order=1)
    def to(self, c, el, D):
        t0, t1, _ = self.span(el); f = np.clip((D - t0) / (t1 - t0), 0, 1); k = (1 - np.sqrt(1 - f) if self.eye > 3e4 else np.cbrt(f)) * (self.N[2] - 1); q = (k, *c); return map_coordinates(self.L, q, order=1), map_coordinates(self.T, q, order=1)

_skies = {}
def sky_for(world, lam, key):
    if (key, lam) not in _skies: _skies[key, lam] = Sky(world, lam, n_mu=40, up=6, around=4)
    return _skies[key, lam]

def ground_colour(p, lam, kind='land'):
    """A stand-in surface: patchwork land or sea."""
    from weather import fbm
    if kind == 'sea': return np.full(len(p), np.interp(lam, [.39, .45, .5, .55, .6, .7], [.05, .045, .032, .018, .008, .004]))
    return None

def compose(q, d, eye, s, world, key, ground=None, ground_T=None, disc=True, lams=LAM, extra=None):
    """Grey cloud numbers q = (S, B, alpha, distance, height) -> spectral radiance [n, wavelength]. ground: albedo [n, wavelength] where hit."""
    out = np.zeros((len(d), len(lams)), np.float32); c = None
    b = d[:, 2] * (R + eye); disc_ = b * b - ((R + eye)**2 - R * R); hit = (d[:, 2] < 0) & (disc_ > 0); far = np.where(hit, -b - np.sqrt(np.maximum(disc_, 0)), 0); cosS = d @ s; el = np.arcsin(np.clip(d[:, 2], -1, 1))
    for k, lam in enumerate(lams):
        sky = sky_for(world, lam, key); A = Aerial(sky, eye, s); c = c or A.coords(d); L = A.sky(c); zc = np.clip(q[:, 4], 0, 9e4)
        # star and sky light at the clouds' height
        zz = np.linspace(0, 1.6e4, 9); up = np.stack(np.meshgrid(np.array([.95, .6, .25]), np.arange(4) * np.pi / 2, indexing='ij'), -1).reshape(-1, 2); dirs = np.stack([np.sqrt(1 - up[:, 0]**2) * np.cos(up[:, 1]), np.sqrt(1 - up[:, 0]**2) * np.sin(up[:, 1]), up[:, 0]], -1)
        amb = np.array([sky.radiance(np.array([0, 0, R + z + 1]), dirs, s)[0].mean() for z in zz]); tr = np.array([np.exp(-_tau_at(sky, z, s[2] + np.sqrt(2 * max(z, 0) / R) * 0)) for z in zz]) * sky.E
        far_L = L.copy(); Tall = A.T[-1]
        if ground is not None:
            Ed, Ef = sky.irradiance(s[2]); g = hit & (ground[:, k] >= 0); lit = 1. if ground_T is None else ground_T; Lg = ground[:, k] / np.pi * (Ed * lit + Ef * (.45 + .55 * lit)); Li, Ti = A.to(c, el, far); far_L = np.where(g, Li + Ti * Lg, far_L)
        if disc: far_L = far_L + np.where(~hit & (cosS > np.cos(.00465)), sky.E / (np.pi * .00465**2) * map_coordinates(A.T[-1], c, order=1), 0)
        Li, Ti = A.to(c, el, q[:, 3]); cl = q[:, 0] * np.interp(zc, zz, tr) + q[:, 1] * np.interp(zc, zz, amb)
        behind = np.maximum(far_L - Li, 0) if ground is None else np.maximum(far_L - Li, 0)
        out[:, k] = Li * q[:, 2] + Ti * cl + (1 - q[:, 2]) * (far_L) if extra is None else Li * q[:, 2] + Ti * (cl + extra[:, k]) + (1 - q[:, 2]) * far_L
    return out
def _tau_at(sky, z, mu): 
    i = np.interp(R + z, sky.r, np.arange(len(sky.r))); return map_coordinates(sky.tauT, [[i], [np.interp(mu, sky.at, np.arange(len(sky.at)))]], order=1)[0]
