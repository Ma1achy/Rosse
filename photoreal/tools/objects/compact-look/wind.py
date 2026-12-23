"""Pulsar magnetosphere and wind at light-cylinder scale. Unit of length: c/Omega. Spin axis +z, straight rays.

Inside r = 1: a dipole with its last closed field lines (L = r / sin^2 = 1). Outside: the current sheet where the retarded
magnetic latitude is zero, which is the exact surface of the oblique split monopole. APPROXIMATE: the join, thickness, and
where the light is made; plasma moves at 0.88 c, so light is boosted by D^3. Real pairs are faster and more tightly beamed.
"""
from common import *


@jit
def plasma(x, y, z, r, kx, ky, kz, t, al):
    """Emissivity (three bands) and the distance to the nearest bright layer."""
    nx = x / r; ny = y / r; nz = z / r; back = r * smooth(0., .8, r); a = t - back; mu = np.sin(al) * (np.cos(a) * nx + np.sin(a) * ny) + np.cos(al) * nz; s2 = max(1 - mu * mu, 1e-5); L = r / s2
    ca = np.cos(-a); sa = np.sin(-a); X = ca * nx - sa * ny; Y = sa * nx + ca * ny; mx = np.cos(al) * X - np.sin(al) * nz; ph = np.arctan2(Y, mx); fx = np.cos(ph); fy = np.sin(ph)
    if r < 1.15:                                                                        # separatrix and the closed zone within it
        w = .035 + .03 * r; d = (L - 1) * s2; n = fbm(fx * 7, fy * 7, 1.2 * r, 501, 6, .68); th = np.exp(1.0 * n)
        e = .22 * np.exp(-(d / w)**2) * th * (r + .06)**-1.1; q = L / 1.0; m = fbm(fx * 9, fy * 9, q * 7, 503, 5, .7)
        cl = .030 * np.exp(1.1 * m) * (r + .1)**-1.6 * (1. if L < 1 else 0.); cap = .10 * np.exp(-((L - 1.) / 1.6)**2) * np.exp(1.2 * n) * (r + .05)**-1.4 if L >= 1 else 0.
        fade = 1 - smooth(.95, 1.15, r); e *= fade; cl *= fade; cap *= fade
    else: e = 0.; cl = 0.; cap = 0.; d = 9.; w = .1
    j = e + cl + cap; dist = abs(d) if r < 1.15 else 9.
    if r > .85:                                                                         # the wavy sheet, torn into flux ropes that ride out at c
        u = r - t; k = .035 * noise(nx * 6, ny * 6, u * 2.2 + 9, 511) + .015 * noise(nx * 15, ny * 15, u * 6, 512) + .02 * nz * 0.; ds = (mu + k * smooth(1., 1.8, r)) * r; ws = .030 + .016 * r
        rope = fbm(nx * 4, ny * 4, nz * 11 + u * 6., 513, 6, .62); knot = ridge(nx * 7, ny * 7, nz * 7 + u * 5., 517, 4, .6); sh = np.exp(-(ds / ws)**2) * (.30 * np.exp(1.05 * rope) + 1.9 * knot**2) * smooth(.85, 1.1, r) * 6.5 * r**-1.6
        halo = .16 * np.exp(-abs(ds) / (.22 + .1 * r)) * r**-2.1 * np.exp(.8 * rope) * smooth(.85, 1.2, r); j += sh + halo; dist = min(dist, max(abs(ds) - 1.5 * ws, 0.) / (1 + r * .9)); w = min(w, ws)
    v = .88 * smooth(.5, 1.6, r); c = min(np.sqrt(x * x + y * y), .9) * (1 - smooth(.7, 1.5, r)); q = np.sqrt(x * x + y * y) + 1e-6; vx = v * nx - c * y / q; vy = v * ny + c * x / q; vz = v * nz; b2 = min(vx * vx + vy * vy + vz * vz, .8); D = np.sqrt(1 - b2) / (1 - (vx * kx + vy * ky + vz * kz)); j *= D**3
    hot = smooth(.0, 1.2, np.log(j * r * r + 1e-9) + 1.6); return j * (.62 - .10 * hot), j * (.80 + .02 * hot), j * (1.45 - .1 * hot), dist, w


@jit
def _row(iy, img, see, cam, w, h, spp, t, al, gal, gain):
    sky = np.zeros(3)
    for ix in range(w):
        for sp in range(spp * spp):
            a = (ix + (sp % spp + rnd(ix, iy, sp, 1)) / spp - w / 2) * cam[12]; b = (h / 2 - iy - (sp // spp + rnd(ix, iy, sp, 2)) / spp) * cam[12]
            dx = cam[3] + a * cam[6] + b * cam[9]; dy = cam[4] + a * cam[7] + b * cam[10]; dz = cam[5] + a * cam[8] + b * cam[11]; n = 1 / np.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n
            ox = cam[0]; oy = cam[1]; oz = cam[2]; bb = ox * dx + oy * dy + oz * dz; rr = ox * ox + oy * oy + oz * oz; c0 = 0.; c1 = 0.; c2 = 0.; D = bb * bb - rr + 196.; s = 0.; e = 0.
            if D > 0: s = max(-bb - np.sqrt(D), .05); e = -bb + np.sqrt(D)
            hit = bb * bb - rr + .0078**2 > 0; s += .05 * rnd(ix, iy, sp, 3)
            if hit: e = -bb
            for k in range(1200):
                if s > e: break
                x = ox + s * dx; y = oy + s * dy; z = oz + s * dz; r = max(np.sqrt(x * x + y * y + z * z), .0078); j0, j1, j2, d, wd = plasma(x, y, z, r, -dx, -dy, -dz, t - s + np.sqrt(rr), al)
                H = min(max(.55 * d, .45 * wd), .05 + .10 * r); H = min(H, .25 * r + .004) ; f = H * (1 - smooth(min(9., .55 * np.sqrt(rr)), min(14., .85 * np.sqrt(rr)), r))   # the drawn wind ends short of the camera
                c0 += f * j0; c1 += f * j1; c2 += f * j2; s += H
            if hit: c0 += 45.; c1 += 60.; c2 += 95.
            else: milky(dx, dy, dz, gal, sky); c0 += gain * sky[0]; c1 += gain * sky[1]; c2 += gain * sky[2]; see[iy, ix] += 1 / (spp * spp)
            n = 1 / (spp * spp); img[iy, ix, 0] += c0 * n; img[iy, ix, 1] += c1 * n; img[iy, ix, 2] += c2 * n


@par
def trace(cam, w, h, spp, t, al, gal, gain):
    img = np.zeros((h, w, 3)); see = np.zeros((h, w))
    for iy in prange(h): _row(iy, img, see, cam, w, h, spp, t, al, gal, gain)
    return img, see


def render(cam, t, tilt, spp=2, sky=None, gain=0.):
    """t is the spin phase in radians."""
    im, see = trace(cam.pack(), cam.w, cam.h, spp, float(t), float(tilt), GAL, gain); return im if sky is None else im + sky.project(cam) / cam.pix**2 * see[..., None] * gain
