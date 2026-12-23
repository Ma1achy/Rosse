"""Millimetre view: the settled layer of sand, marched as a thin warm sheet with its own Gaussian height, from the sand map of flow.py.
EXACT: absorption and glow along the ray. APPROXIMATE: closed-form midplane temperature, self-scattering as a factor on the source."""
import math
import numpy as np
from numba import njit, prange
from volume import *
from light import bnu
import dust
from core import AU, C

AUCM = AU * 100


@njit(cache=True, parallel=True, fastmath=True)
def _march(P, D, sig, rout, hl, ka, eps, cst, nu3, L4, pos, fwd, right, up, fov, w, h, ss, pl):
    out = np.zeros((h, w)); lm = math.log(P[RMAP]); sd = int(P[SEED])
    for jy in prange(h):
        np.random.seed(jy + 5)
        for ix in range(w):
            for q in range(ss):
                u = (ix + np.random.random() - w / 2) / w * 2 * fov; v = -(jy + np.random.random() - h / 2) / w * 2 * fov
                dx, dy, dz = fwd[0] + u*right[0] + v*up[0], fwd[1] + u*right[1] + v*up[1], fwd[2] + u*right[2] + v*up[2]; n = 1 / math.sqrt(dx*dx + dy*dy + dz*dz); dx *= n; dy *= n; dz *= n
                b = pos[0]*dx + pos[1]*dy + pos[2]*dz; d = b*b - (pos[0]**2 + pos[1]**2 + pos[2]**2 - (rout * 2.2)**2)
                if d <= 0: continue
                t = max(-b - math.sqrt(d), 0.0); end = -b + math.sqrt(d); T = 1.0; I = 0.0
                while t < end and T > 1e-3:
                    x, y, z = pos[0] + t*dx, pos[1] + t*dy, pos[2] + t*dz; r = math.sqrt(x*x + y*y + z*z); x, y, z = tilted(P, r, x, y, z)
                    R = math.sqrt(x*x + y*y) + 1e-6; H = hl * R * (R / 100)**0.15 + 0.02
                    ds = max(0.35 * (H if abs(z) < 4 * H else abs(z) - 3.2 * H) / max(abs(dz), 0.02 if abs(z) < 4 * H else 0.004 ), 0.02); ds = min(ds, 0.02 * max(R, 1.0) if abs(z) < 5 * H else 0.2 * R + abs(z)); ds *= 0.6 + 0.8 * np.random.random()
                    if abs(z) < 5 * H and R > 0.3 and R < rout * 2.2:
                        lr = math.log(R); f = map_at(D, lr - lm, math.atan2(y, x) - P[ROT]); e = 1 / (1 + (R / rout)**9)
                        s = sig * (R / P[RS])**-0.8 * f * e / (1 + math.exp(-(R / P[RIN] - 1.25) / 0.09))
                        k = ka * s / (2.5066 * H * AUCM) * math.exp(-0.5 * (z / H)**2) * ds * AUCM
                        tk = (((88 * L4) * R**-0.41)**4 + 9.0**4)**0.25; a = -math.expm1(-k)
                        for p in range(pl.shape[0]):
                            q2 = ((x - pl[p, 0])**2 + (y - pl[p, 1])**2) / pl[p, 2]**2
                            if q2 < 9: tk += pl[p, 3] * math.exp(-q2)
                        I += T * a * bnu(cst, nu3, tk) * eps; T *= 1 - a
                    t += ds
                out[jy, ix] += I / ss
    return out


def view(scene, cam, um=1250.0, earth=45.0, h_mm=0.008, rout=None, ss=2, beam_au=0.0, dist=None, amax=2000.0):
    """Brightness temperature (K). `earth`: Earth masses of sand."""
    p = scene.p; nu = C * 1e6 / um; ka, ks, g = dust.large(um, amax); al = ks * (1 - g) / (ka + ks * (1 - g)); eps = 2 * math.sqrt(1 - al) / (1 + math.sqrt(1 - al)); rout = rout or 0.85 * p[RD]
    sig = earth * 5.9722e27 / (2 * math.pi * p[RS]**0.8 * rout**1.2 / 1.2 * AUCM**2); cst = 4.799243e-11 * nu; nu3 = 1.4745e-47 * nu**3
    pl = np.array([(*q['pos'][:2], 0.8, 30.0) for q in scene.planets]).reshape(-1, 4)
    I = _march(p, scene.D, sig, rout, h_mm, ka, eps, cst, nu3, scene.lum**0.25, cam.pos, cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, ss, pl)
    if beam_au:
        from scipy.ndimage import gaussian_filter
        I = gaussian_filter(I, beam_au / 2.355 / (dist * cam.pix))
    return I * cst / nu3                                                       # Rayleigh-Jeans brightness temperature, as ALMA pictures use


def heat(t, hi, power=0.75):
    import matplotlib; return matplotlib.colormaps['inferno'](np.clip(t / hi, 0, 1)**power)[..., :3]
