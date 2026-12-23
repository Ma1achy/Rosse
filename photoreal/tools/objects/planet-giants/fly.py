"""Among the clouds of a giant: three decks at their true pressures, thunderheads and clearings as marched volumes.
Heights are km above the 5-bar level: ammonium hydrosulphide deck near 20-30, ammonia deck near 50-62, storm heads to 90.
Voxels and light from planet-atmospheres/clouds.py. APPROXIMATE: colour per layer, cheap cloud light, voxels of 0.6-1 km."""
import sys, os
import numpy as np
from numba import njit, prange
import columns as C, scenes as SC, clouds as CL, worlds
from light import *
from optics import to_xyz, xyz_to_rgb, sun_irradiance
from weather import noise, fbm
from dataclasses import replace
R = 6.99e7; SC.R = R

@njit(cache=True, fastmath=True)
def _st(a, b, x): x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)
@njit(cache=True, fastmath=True)
def pfbm(x, y, z, s, oc, p, gain=.55):
    a = 1.; v = r = 0.; f = 1.; q = p
    for o in range(oc): r += a * CL.pnoise(x * f, y * f, z * f, s + 13 * o, q); v += a * a; a *= gain; f *= 2; q *= 2
    return r / np.sqrt(v)
@njit(parallel=True, cache=True, fastmath=True)
def _decks(n, nz, dx, dz, seed, canyon, cover, shear):
    """Extinction (1/km) of the two lower decks on a periodic box; lengths km. canyon: half-width of a winding gap along y (0: none)."""
    e = np.zeros((n, n, nz), np.float32); L = n * dx
    for i in prange(n):
        for j in range(n):
            x, y = (i + .5) * dx, (j + .5) * dx; u, v = x / L, y / L
            wx, wy = pfbm(u * 3, v * 3, .3, seed, 3, 3), pfbm(u * 3, v * 3, 7.3, seed + 1, 3, 3)                       # warp: air wrapped by eddies
            a = pfbm(u * 2 + .10 * wx, v * 6 + .22 * wy, 1.7, seed + 2, 5, 2) if shear else pfbm(u * 4 + .1 * wx, v * 4 + .1 * wy, 1.7, seed + 2, 5, 4)
            cell = CL.worley(u * 22 + .5 * wx, v * 22 + .5 * wy, .5, seed + 5, 22); cell2 = CL.worley(u * 58 + .8 * wx, v * 58 + .8 * wy, 1.5, seed + 6, 58); fine = pfbm(u * 48, v * 48, 2.2, seed + 7, 4, 48)
            gap = 9.
            if canyon > 0: c = L * .5 + 26. * np.sin(2 * np.pi * v) + 9. * np.sin(6 * np.pi * v + 1.) + 5. * wx; gap = abs(x - c) / canyon + .16 * a
            m = _st(cover - .55, cover + .55, a + .35 * cell) if canyon <= 0 else _st(.95, 1.25, gap) * _st(-1.6, -.9, a)
            t1 = 55. + 5. * m + 4.2 * (cell - .35) * m + 2.4 * (cell2 - .35) * m + .7 * fine; b1 = 49.5 + .5 * fine                          # ammonia
            t2 = 26. + 3.2 * wx + 5. * (CL.worley(u * 16 + .4 * wy, v * 16, 3.5, seed + 8, 16) - .4) + 2.6 * (CL.worley(u * 44, v * 44, 4.5, seed + 9, 44) - .4) + .8 * fine
            for k in range(nz):
                z = (k + .5) * dz
                if m > .01 and b1 - 1 < z < t1 + 2: e[i, j, k] = 1.5 * m * _st(b1 - .8, b1 + .8, z) * _st(t1 + 1., t1 - 1.6, z) * (1 + .3 * fine)
                if z < t2 + 2: e[i, j, k] = max(e[i, j, k], .9 * _st(t2 + 1.2, t2 - 2., z) * _st(12., 16., z))
                # shreds in the gap between
                if 30 < z < 50:
                    q = pfbm(u * 14, v * 14, z / 9., seed + 11, 4, 14); e[i, j, k] = max(e[i, j, k], .10 * _st(1.1, 2.4, q + .4 * a))
    return e
def heads(e, dx, dz, towers, seed):
    """Thunderheads: (x, y, width, top) km. Bubbles on bubbles from the water level, spreading where they stop rising."""
    n, _, nz = e.shape; g = np.random.default_rng(seed); S = []
    for x, y, w, top in towers:
        for f, r in ((1., 0.), (.86, .22), (.80, .26), (.92, .12), (.72, .34)):                     # a clump of rising shafts of unlike height
            a = g.uniform(0, 6.28); S += CL.bubbles(g, (x + r * w * np.cos(a)) * 1e3, (y + r * w * np.sin(a)) * 1e3, 34e3, w * .62 * 1e3, ((top - 34) * f) * 1e3, (.10, .03), 4, (24, 12, 6), .40)
        for i in range(int(6 + w / 5)): a = g.uniform(0, 6.28); q = w * g.uniform(.45, .95); ww = w * g.uniform(.25, .5); S += CL.bubbles(g, (x + q * np.cos(a)) * 1e3, (y + q * np.sin(a)) * 1e3, 40e3, ww * 1e3, min((top - 40) * g.uniform(.35, .75), 45) * 1e3, (.05, 0.), 3, (13, 8), .44)
    D = np.full(e.shape, -1e5, np.float32); CL._fill(D, np.array(S), dx * 1e3, dz * 1e3, True); return _merge(e, D, dx, dz, seed)
@njit(parallel=True, cache=True, fastmath=True)
def _merge(e, D, dx, dz, seed):
    n, _, nz = e.shape; L = n * dx
    for i in prange(n):
        for j in range(n):
            for k in range(nz):
                v = D[i, j, k] * 1e-3
                if v < -1.4: continue
                x, y, z = (i + .5) * dx, (j + .5) * dx, (k + .5) * dz; b = 0.; a = 1.; f = 1 / 5.
                for o in range(3): b += a * (.62 - .9 * abs(noise(x * f, y * f, z * f, seed + 20 + o))); a *= .55; f *= 2.1
                e[i, j, k] = max(e[i, j, k], 2.2 * _st(-.4, .9, v + 1.1 * b))
    return e
def anvil(e, dx, dz, x, y, r, top, lean, seed):
    return _anvil(e, dx, dz, x, y, r, top, lean, seed)
@njit(parallel=True, cache=True, fastmath=True)
def _anvil(e, dx, dz, cx, cy, rad, top, lean, seed):
    n, _, nz = e.shape
    for i in prange(n):
        for j in range(n):
            x, y = (i + .5) * dx - cx, (j + .5) * dx - cy; w = fbm(x / 30, y / 30, 1., seed, 4); xx = x - lean * max(x, 0.) * .0; r = np.sqrt((xx / (rad * (1.9 if x > 0 else .8)))**2 + (y / rad)**2) * (1 + .12 * w)
            if r > 1.3: continue
            th = 5.5 * max(1 - r, 0.)**.6 + .5
            for k in range(nz):
                z = (k + .5) * dz; u = (top - z + 1.2 * w * r) / th
                if -.1 < u < 1.4: f = fbm(x / 34., y / 5., z / 5., seed + 3, 5); e[i, j, k] = max(e[i, j, k], .45 * _st(-.05, .2, u) * _st(1.2, .5, u) * _st(1.15, .5, r + .22 * f))
    return e

@njit(parallel=True, cache=True)
def _depth(r, ext, r0, el, D):
    """Optical depth from the eye to each distance: a straight sum over the shells. Thick air needs it; ratios of far depths underflow."""
    out = np.zeros(D.shape)
    for i in prange(el.size):
        c = np.sin(el[i]); t = tau = 0.; k = 0
        while k < D.shape[0]:
            h = min(max(400., .02 * t), D[k, i] - t)
            if h <= 1e-3: out[k, i] = tau; k += 1; continue
            m = t + .5 * h; R_ = np.sqrt(r0 * r0 + m * m + 2 * r0 * m * c); j = np.searchsorted(r, R_) - 1
            if 0 <= j < ext.size: tau += ext[j] * h
            t += h
    return out
class Air(SC.Aerial):
    N = (96, 20, 34)
    def __init__(self, sky, eye, s):
        ne, na, nd = self.N; self.eye = eye; self.top = sky.r[-1]; self.dip = -np.arccos(min(R / (R + eye), 1.)); q = np.linspace(-1, 1, ne); el = self.dip + np.where(q < 0, -(np.pi / 2 + self.dip) * q**2 - 1e-4, (np.pi / 2 - self.dip) * q**2 + 1e-4)
        az = np.linspace(0, 1, na)**1.5 * np.pi; self.saz = saz = np.arctan2(s[0], s[1]); E, A = np.meshgrid(el, az, indexing='ij'); d = np.stack([np.cos(E) * np.sin(A + saz), np.cos(E) * np.cos(A + saz), np.sin(E)], -1).reshape(-1, 3); o = np.array([0, 0, R + eye]); L0, _ = sky.radiance(o, d, s, ground=False)
        t0, t1, _ = self.span(el); D = np.stack([t0 + (t1 - t0) * (k / (nd - 1))**3 for k in range(nd)]); T = np.exp(-_depth(sky.r, sky.ext, R + eye, el, D)); self.T = np.repeat(T[:, :, None], na, 2); self.L = np.zeros_like(self.T)
        for k in range(1, nd): L1, _ = sky.radiance(o + d * np.repeat(D[k] * (1 if k < nd - 1 else 1 - 1e-9), na)[:, None], d, s, ground=False) if k < nd - 1 else (0 * L0, 0); self.L[k] = np.maximum(L0 - self.T[k].ravel() * L1, 0).reshape(ne, na)
        self.full = L0.reshape(ne, na)
    def span(self, el):
        t0, t1, hit = super().span(el); return t0, t1, hit

def tint(z, lam):
    """Share of light kept by many scatterings at each height: fresh ammonia white, hydrosulphide tawny, water grey-blue below."""
    t = np.interp(lam, [.40, .44, .48, .52, .56, .60, .64, .69], [.36, .44, .55, .66, .76, .84, .88, .90]); w = np.interp(lam, [.40, .52, .69], [.90, .965, .985]); b = np.interp(lam, [.40, .52, .69], [.42, .42, .36])
    a = np.clip((z - 34) / 14, 0, 1)[:, None]; a = a * a * (3 - 2 * a); c = np.clip((22 - z) / 12, 0, 1)[:, None]; return (t * (1 - a) + w * a) * (1 - c) + b * c
def air(haze=.16, red=.5):
    w = worlds.jupiter('mean'); w.particles = [worlds.Particles('dyed haze', haze, worlds.with_gas(.55, .05), table=C.dye(red))]; w.ground = [[.40, .10], [.5, .15], [.6, .17], [.7, .16]]; return w

def view(vol, light, eye, s, W, H, fov, pitch, yaw, world, key, ss=1, detail=.55, step=None, extra=None, tmax=2.4e6, lams=C.LAM):
    """Linear light (cd/m2) of one view. eye km; s star direction."""
    d = SC.rays(W, H, fov, pitch, yaw, ss).reshape(-1, 3); o = np.array(eye, float) * 1e3; q = CL.march(vol, o, d, s, step, tmax, light, near_detail=detail).astype(float); T = tint(q[:, 4] / 1e3, lams); out = np.zeros((len(d), len(lams)), np.float32); c = None; h = o[2]
    zz = np.linspace(0, 1.1e5, 12); up = np.array([[.95, 0], [.6, 1.], [.6, 3.], [.6, 5.], [.25, 0.], [.25, 2.], [.25, 4.]]); D = np.stack([np.sqrt(1 - up[:, 0]**2) * np.cos(up[:, 1]), np.sqrt(1 - up[:, 0]**2) * np.sin(up[:, 1]), up[:, 0]], -1); b = d[:, 2] * (R + h); hit = (d[:, 2] < 0) & (b * b - ((R + h)**2 - R * R) > 0); el = np.arcsin(np.clip(d[:, 2], -1, 1)); cs = d @ s
    for k, lam in enumerate(lams):
        sky = SC.sky_for(world, float(lam), key); A = Air(sky, h, s); c = c or A.coords(d); far = A.sky(c); Td = map_coordinates(A.T[-1], c, order=1)
        amb = np.array([sky.radiance(np.array([0, 0, R + z + 1]), D, s)[0].mean() for z in zz]); tr = np.array([np.exp(-SC._tau_at(sky, z, s[2] + np.sqrt(2 * z / R) * .5)) for z in zz]) * sky.E; z = np.clip(q[:, 4], 0, 1.1e5)
        g = np.interp(lam, [.4, .5, .6, .7], [.05, .08, .10, .10]) / np.pi * sky.E * max(s[2], .01); far = far + np.where(hit, Td * g, np.where(cs > np.cos(.00465 / 5.2), sky.E / (np.pi * (.00465 / 5.2)**2) * Td, 0)); Li, Ti = A.to(c, el, q[:, 3])
        cl = (q[:, 0] * np.interp(z, zz, tr) + q[:, 1] * np.interp(z, zz, amb)) * T[:, k]; out[:, k] = Li * q[:, 2] + Ti * (cl + (0 if extra is None else extra(q, d)[:, k])) + (1 - q[:, 2]) * far
    from giants import rgb
    return rgb(np.maximum(out, 0)).reshape(H, ss, W, ss, 3).mean((1, 3))
from scipy.ndimage import map_coordinates
def volume(e, dx, dz): return CL.Volume(e * 1e-3, dx * 1e3, dz * 1e3, 0., 0., 0., True, R)

def towers_scene(n=448, seed=3):
    dx, dz = 1., .7; e = _decks(n, 140, dx, dz, seed, 0., -.75, True); c = n / 2
    e = heads(e, dx, dz, [(c - 28, c + 10, 46, 93), (c + 48, c + 62, 34, 84), (c - 108, c + 96, 42, 90), (c + 120, c + 20, 26, 78), (c + 24, c - 58, 15, 72), (c - 62, c - 66, 12, 69)], seed); e = _anvil(e, dx, dz, c - 14., c + 12., 46., 88., 0., seed); e = _anvil(e, dx, dz, c - 98., c + 98., 34., 86., 0., seed + 4); return volume(e, dx, dz)
def canyon_scene(n=448, seed=8):
    dx, dz = .8, .7; e = _decks(n, 140, dx, dz, seed, 21., 0., False); L = n * dx; e = heads(e, dx, dz, [(L * .5 + 58, L * .62, 26, 84), (L * .5 - 62, L * .5, 18, 74), (L * .5 - 40, L * .95, 24, 80)], seed); return volume(e, dx, dz)
if __name__ == '__main__':
    import time; t = time.time(); which, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ss = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    if which == 'towers': v = towers_scene(); L = 448.; s = SC.star(7., 78.); eye, fov, pitch, yaw = (L / 2 + 30, L / 2 - 128, 76.), 64, -3., -9.
    else: v = canyon_scene(); L = 448 * .8; s = SC.star(24., 74.); eye, fov, pitch, yaw = (L / 2 + 4, 6., 57.), 66, -7., 4.
    li = v.light(s, True); print('light', time.time() - t, flush=True); X = view(v, li, eye, s, W, H, fov, pitch, yaw, air(), 'jupair2', ss); print('view', time.time() - t); np.save(out + '.npy', X.astype('f4')); Y = X @ LUM; e = .40 / np.median(Y); print('median', np.median(Y)); save(out, film(glare(X), e, sat=1.15))
