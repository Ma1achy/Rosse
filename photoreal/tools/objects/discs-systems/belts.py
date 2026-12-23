"""Debris belts and zodiacal dust: thin dust, so light is one scattering plus thermal glow, and densities add along the ray.

EXACT: the sum along the ray to the step used. APPROXIMATE: profiles; three-lobe phase function (values PRIOR, in the range measured
for bright belts); blackbody-like grains. Lengths au. A belt row holds what system.Belt holds, plus a halo of blown-out grains.
"""
import math
import numpy as np
from numba import njit, prange
from core import *
from field import noise

NB = 16
(R0, WIDTH, HR, INC, NODE, ECC, PERI, TAU, HALO, CLUMP, CLN, CLPHI, SEED, INNER, KINDB, LUMP) = range(NB)
LOBES = np.array([[0.62, 0.72], [0.28, 0.20], [0.10, -0.30]])                 # weight, g: forward peak, body, backscatter
OMEGA = 0.45                                                                  # share of intercepted light scattered, PRIOR


@njit(cache=True)
def opacity(B, x, y, z):
    """Cross-section per volume, 1/au, of all belts at a point."""
    tot = 0.0
    for k in range(B.shape[0]):
        b = B[k]
        if b[TAU] <= 0: continue
        cn, sn, ci, si = math.cos(b[NODE]), math.sin(b[NODE]), math.cos(b[INC]), math.sin(b[INC])
        u, v = x*cn + y*sn, -x*sn + y*cn
        v, w = v*ci + z*si, -v*si + z*ci
        R = math.sqrt(u*u + v*v)
        if R < 1e-6: continue
        f = math.atan2(v, u); a = b[R0] * (1 - b[ECC]**2) / (1 + b[ECC] * math.cos(f - b[PERI] + b[NODE]))   # the ellipse this belt follows
        s = b[WIDTH] / 2.3548 * a / b[R0]; d = (R - a) / s
        if b[KINDB] == 1:                                                     # a spread-out fan, as our own zodiacal cloud (Kelsall et al. 1998 form)
            zz = abs(w) / R; g = zz * zz / (2 * 0.189) if zz < 0.189 else zz - 0.189 / 2
            tot += b[TAU] / (0.35 * b[R0]) * (R / b[R0])**-1.34 * math.exp(-4.14 * g**0.942) * (1 / (1 + (R / (2.2 * b[R0]))**6)) * (R > b[INNER])
            continue
        q = math.exp(-0.5 * d * d) if d < 0 else math.exp(-0.5 * min(d, 60.0)**2) * (1 - b[HALO]) + b[HALO] * (R / a)**-2.5 * (1 - math.exp(-0.5 * d * d) * 1.0)
        # Drag brings a little dust inwards, at constant optical depth.
        if d < 0: q = max(q, 0.012 / (1 + (b[INNER] / R)**8) if b[INNER] > 0 else 0.012)
        h = b[HR] * R * (1 + 0.4 * max(R / a - 1, 0.0))
        e = abs(w / h) ; q *= math.exp(-0.5 * e**1.6)
        if q < 1e-9: continue
        if b[CLUMP] > 0:                                                      # resonant clumps turn with the planet
            q *= 1 + b[CLUMP] * math.cos(b[CLN] * (f - b[CLPHI]) + 3 * (R / a - 1))
        if b[LUMP] > 0:                                                       # debris of recent collisions, sheared into arcs
            q *= max(1 + b[LUMP] * (noise(8 * math.log(R), f / 6.2831853 * 9 + 20 * math.log(R / a), w / h, 9, int(b[SEED])) +
                                    0.6 * noise(23 * math.log(R), f / 6.2831853 * 26 + 60 * math.log(R / a), 2 * w / h, 26, int(b[SEED]) + 3)), 0.2)
        tot += b[TAU] * q / (2.75 * h)
    return tot


@njit(cache=True, parallel=True)
def march(B, eye, dirs, lum, star, nus, lam, n, rmax, a_blow, tmax):
    """I_nu for each ray. n steps spread by angle about the star, so that near and far parts get equal care."""
    nr, nb = dirs.shape[0], len(nus); I = np.zeros((nr, nb)); T = np.ones(nr)
    for q in prange(nr):
        dx, dy, dz = dirs[q]; b = eye[0]*dx + eye[1]*dy + eye[2]*dz; p2 = eye[0]**2 + eye[1]**2 + eye[2]**2 - b*b
        if p2 > rmax * rmax: continue
        p = math.sqrt(max(p2, 1e-12)); L = math.sqrt(rmax*rmax - p2); s0 = max(b, -L); s1 = min(b + tmax[q], L)
        if s1 <= s0: continue
        m = max(p, 0.02)
        u0, u1 = math.asinh(s0 / m), math.asinh(s1 / m); tau = 0.0
        # Crossings of the plane are where thin belts sit: half the steps go there.
        zc = -eye[2] / dz + b if abs(dz) > 1e-9 else 1e30; Rc = math.sqrt(p2 + zc*zc) if abs(zc) < 1e6 else 0.0
        hw = 0.45 * Rc / max(abs(dz), 0.12) if s0 < zc < s1 else 0.0
        for part in range(2 if hw > 0 else 1):
            lo, hi = (max(zc - hw, s0), min(zc + hw, s1)) if part == 1 else (s0, s1)
            for i in range(n):
                if part == 0:
                    a, c = m * math.sinh(u0 + (u1 - u0) * i / n), m * math.sinh(u0 + (u1 - u0) * (i + 1) / n)
                    s = m * math.sinh(u0 + (u1 - u0) * (i + 0.5) / n); ds = c - a
                    if hw > 0 and zc - hw < s < zc + hw: continue
                else: s = lo + (hi - lo) * (i + 0.5) / n; ds = (hi - lo) / n
                t = s - b; x, y, z = eye[0] + t*dx, eye[1] + t*dy, eye[2] + t*dz
                k = opacity(B, x, y, z)
                if k <= 0: continue
                r = math.sqrt(x*x + y*y + z*z); c = -s / r; dt = k * ds; tau += dt
                ph = 0.0
                for l in range(3):
                    g = LOBES[l, 1]; e = 1 + g*g - 2*g*c; ph += LOBES[l, 0] * (1 - g*g) / (12.566370614 * e * math.sqrt(e))
                td = 278.3 * lum**0.25 / math.sqrt(r)
                for w in range(nb):
                    # Grains stop scattering and glowing well once the wave is longer than 2 pi a; 1.3 mm sees large ones only.
                    qe = 1 / (1 + (lam[w] / 60.0)**0.9)
                    I[q, w] += dt * (OMEGA * star[w] / (r*r) * ph + (1 - OMEGA) * qe * 1.4745e-47 * nus[w]**3 / math.expm1(min(4.79924e-11 * nus[w] / td, 500.0)))
        T[q] = math.exp(-tau)
    return I, T


def rows(s, ticks=0, zodi=0.0, lump=0.25):
    """Array for `march` from a generated System. zodi adds a fan of that optical depth at 1 au."""
    from orbits import phase
    out = []
    pl = {p.index: p for p in s.planets}
    for k, b in enumerate(s.belts):
        r = np.zeros(NB); r[[R0, WIDTH, HR, INC, NODE, ECC, PERI, TAU]] = b.r, b.width, b.height, b.inc, b.node, b.e, b.peri, b.tau
        r[HALO] = 0.12 if b.parent == 'icy' else 0.0; r[LUMP] = lump; r[SEED] = (s.key + 31 * k) & 0xFFFF
        r[INNER] = max([p.a for p in s.planets if p.a < b.r and p.mass > 10], default=0.05 * b.r)
        if b.clump > 0:
            p = pl[b.clump_planet]; r[CLUMP], r[CLN] = b.clump, 2; r[CLPHI] = 2 * math.pi * phase(p.phase0, p.rate, ticks) + p.peri + p.node
        out.append(r)
    if zodi > 0:
        r = np.zeros(NB); r[R0], r[TAU], r[KINDB], r[INNER], r[WIDTH] = 1.0, zodi, 1, 0.03, 1; out.append(r)
    return np.array(out) if out else np.zeros((1, NB))


def image(B, cam, lum, teff, um, n=48, rmax=None, tmax=None):
    from transfer import planck
    um = np.array(um, float); nu = C * 1e6 / um; rs = math.sqrt(lum) * (TSUN / teff)**2 * RSUN / AU
    star = np.array([math.pi * planck(v, teff) for v in nu]) * rs**2
    rmax = rmax or 6 * max(b[R0] for b in B); d = cam.dirs(); a_blow = 0.4 * lum
    I, T = march(B, cam.eye, d, lum, star, nu, um, n, rmax, a_blow, np.full(len(d), 1e30) if tmax is None else tmax)
    return cam.down(I), cam.down(T[:, None])[..., 0]
