"""Dust round an active nucleus and the gas its light reaches. Lengths in pc (nucleus) or kpc (galaxy).
Direct light from the centre is exact along every direction (a spherical table of optical depth). APPROXIMATE: one scattering plus
a diffuse term for the rest, dust temperature from the local flux with a trapped-infrared floor, gas shapes from recipes."""
import numpy as np
from numba import njit, prange
from noise import gnoise, gnoise3, fbm, rnd, FM
from field import rowof, unit

H_, C_, K_ = 6.62607e-27, 2.99792e10, 1.380649e-16; PC = 3.0857e18
WV = np.array([.63, .54, .45]); KV = np.array([.80, 1., 1.27])  # eye bands (um) and extinction relative to 0.54 um
WI = np.array([30., 12., 3.6]); KI = np.array([.030, .055, .055])  # infrared bands; the 12 um value sits beside the silicate feature


@njit(**FM)
def torus(x, y, z, t, Q):
    """Dust as optical depth (0.54 um) per pc. Q: sublimation radius, column scale, open half-angle (rad), wind share, roughness, seed.
    A flared, turbulent sheet that fades with radius, streamers falling through it, and a ragged wind along the wall of a hollow cone. No surface anywhere."""
    r = np.sqrt(x * x + y * y + z * z); rd = Q[0]
    if r < .6 * rd: return 0.
    rh = np.sqrt(x * x + y * y) + 1e-9; phi = np.arctan2(y, x); mu = abs(z) / r; lr = np.log(r / rd); sd = int(Q[5])
    w = gnoise3(x / r * 1.6 + 3, y / r * 1.6, 1.1 * lr + z / r * 1.3, sd + 1); zz = z / rh + .16 * w[0]; an = phi + 1.7 * lr + .35 * w[4]
    # sublimation front: not a sphere, since the disc shines less toward its own plane
    front = 1 / (1 + np.exp(-(r / rd - (.35 + .75 * np.sqrt(mu * (1 + 2 * mu) / 3)) * (1 + .30 * w[8])) / .07))
    # turbulence on 6 octaves in flow coordinates (log r, unrolled angle, height); streaks along the spiral
    u0, u1, u2 = 2.1 * np.cos(an) + .5 * w[4], 2.1 * np.sin(an) + .5 * w[8], 1.9 * lr + 0.7 * w[0]; v = 2.6 * zz; o = 2.5
    n1 = fbm(u0 * 1.5, u1 * 1.5 + 1.3 * v, u2 * 1.5 + v, sd + 11, 6, .72); rg = gnoise(u0 * 3 + n1, u1 * 3 + v, u2 * 3 + 2 * v, sd + 31)[0]; rg = 1 - 3.2 * abs(rg)
    hh = .20 * (r / rd)**.13; sheet = np.exp(-.5 * (zz / hh)**2) * (rd / r)**1.35 * np.exp(Q[4] * 3.4 * n1 + .8 * rg - Q[4]**2 * .5) * np.exp(-(r / (14 * rd))**2)
    # wind: wisps drawn out along the flow, so the noise is long in r
    c0 = np.cos(Q[2] + .10 * w[4]); wall = np.exp(-((mu - c0) / (.10 + .02 * lr))**2); q0, q1 = 3.4 * np.cos(phi + .5 * lr) + .6 * w[0], 3.4 * np.sin(phi + .5 * lr) + .6 * w[4]
    n2 = fbm(q0 * 1.3, q1 * 1.3 + 4 * mu, 1.15 * lr - .3 * t, sd + 51, 6, .75); thin = 1 - 3. * abs(gnoise(q0 * 2.4 + n2, q1 * 2.4 + 6 * mu, 1.6 * lr - .3 * t, sd + 71)[0])
    wind = Q[3] * (wall + .05) * (rd / r)**1.55 * np.exp(3.6 * n2 + 1.3 * thin - 1.6) * np.exp(-(r / (15 * rd))**2) * min(1., (r / rd - .6))
    return Q[1] / rd * front * (sheet + max(wind, 0.))


@njit(parallel=True, **FM)
def table(Q, r0, r1, nr, nt, nf, t):
    """Optical depth from the centre to each cell of a spherical grid (log r, cos theta, phi)."""
    o = np.zeros((nf, nt, nr), np.float32); lr = np.log(r1 / r0) / nr
    for i in prange(nf):
        ph = (i + .5) / nf * 2 * np.pi; c, s = np.cos(ph), np.sin(ph)
        for j in range(nt):
            mu = (j + .5) / nt * 2 - 1; st = np.sqrt(1 - mu * mu); a = 0.
            for k in range(nr): ra = r0 * np.exp(lr * k); rb = r0 * np.exp(lr * (k + 1)); r = r0 * np.exp(lr * (k + .5)); d = torus(r * st * c, r * st * s, r * mu, t, Q) * (rb - ra); o[i, j, k] = a + .5 * d; a += d
    return o


@njit(**FM)
def look(o, r0, r1, x, y, z):
    nf, nt, nr = o.shape; r = np.sqrt(x * x + y * y + z * z); k = np.log(max(r, r0 * 1.0001) / r0) / np.log(r1 / r0) * nr - .5; j = (z / max(r, 1e-9) + 1) * .5 * nt - .5; i = (np.arctan2(y, x) / (2 * np.pi)) % 1. * nf - .5
    k = min(max(k, 0.), nr - 1.001); j = min(max(j, 0.), nt - 1.001); i0 = int(np.floor(i)); fi = i - i0; j0, k0 = int(j), int(k); fj, fk = j - j0, k - k0; a = 0.
    for di in range(2):
        for dj in range(2):
            for dk in range(2): a += (fi if di else 1 - fi) * (fj if dj else 1 - fj) * (fk if dk else 1 - fk) * o[(i0 + di) % nf, j0 + dj, k0 + dk]
    return a


@njit(inline='always', **FM)
def planck(um, T): n = C_ / (um * 1e-4); x = H_ * n / (K_ * T); return 2 * H_ * n**3 / C_**2 / (np.exp(min(x, 600.)) - 1)


@njit(parallel=True, **FM)
def march(w, h, eye, fwd, right, up, par, Q, o, r0, r1, lum, t, seed, bands, kap, ir, src, hblr):
    """I_nu (cgs) in three bands. lum: bolometric erg/s. src: L_nu of the centre in the bands. ir: thermal picture, no scattering."""
    out = np.zeros((h, w, 7)); tan = 0.
    for irw in prange(h):
        iy = rowof(irw, h); I = np.zeros(3); Tt = np.zeros(3)
        for ix in range(w):
            sx, sy = (ix + .5) / w * 2 - 1, 1 - (iy + .5) / h * 2
            if par: ox, oy, oz = eye[0] + sx * right[0] + sy * up[0], eye[1] + sx * right[1] + sy * up[1], eye[2] + sx * right[2] + sy * up[2]; dx, dy, dz = fwd[0], fwd[1], fwd[2]
            else: ox, oy, oz = eye[0], eye[1], eye[2]; dx, dy, dz = fwd[0] + sx * right[0] + sy * up[0], fwd[1] + sx * right[1] + sy * up[1], fwd[2] + sx * right[2] + sy * up[2]; m = 1 / np.sqrt(dx * dx + dy * dy + dz * dz); dx *= m; dy *= m; dz *= m
            b = -(ox * dx + oy * dy + oz * dz); cc = ox * ox + oy * oy + oz * oz - b * b; q = r1 * r1 - cc; I[:] = 0; Tt[:] = 1; aft = np.ones(3)
            if q <= 0: out[iy, ix, 3:6] = 1; continue
            l = max(b - np.sqrt(q), 0. if not par else -1e9); l1 = b + np.sqrt(q); jit = rnd(ix, iy, seed); n = 0
            while l < l1 and n < 1500:
                x, y, z = ox + l * dx, oy + l * dy, oz + l * dz; r = np.sqrt(x * x + y * y + z * z); st = min(max(.016 * r, .02 * Q[0]), .3 * Q[0] + .02 * r); st = st * jit if n == 0 else st; d = torus(x, y, z, t, Q); mu = abs(z) / max(r, 1e-9); ani = 2 * mu * (1 + 2 * mu) / 3 * 1.0 + .03; rp = max(r, .05 * Q[0]) * PC
                if d > 1e-5:
                    tau = look(o, r0, r1, x, y, z); dif = .06 * np.exp(-tau * .02); heat = lum * ani / (4 * np.pi * rp * rp) * (np.exp(-1.6 * tau) + dif)
                    T = min(1500. * (heat / (lum * .67 / (4 * np.pi * (Q[0] * PC)**2)))**(1 / 5.6), 1700.); csc = -(x * dx + y * dy + z * dz) / max(r, 1e-9)  # centre -> cloud -> eye
                    g = .55; hg = (1 - g * g) / (1 + g * g - 2 * g * csc)**1.5 * .5 + .5
                    for c in range(3):
                        k = kap[c]; dt = d * k * st; e = np.exp(-dt); S = planck(bands[c], T) * (1. if ir else .45)
                        if not ir: S += .55 * src[c] * ani / (4 * np.pi * rp * rp) / (4 * np.pi) * (np.exp(-tau * k) * hg + .22 * np.exp(-tau * k * .30))
                        I[c] += Tt[c] * S * (1 - e); Tt[c] *= e
                if hblr > 0 and r < .55 * Q[0]:  # broad-line clouds: many small dense clouds, seen as a patchy glow; hydrogen light, a little violet from the series limit
                    a = r / (.3 * Q[0]); n3 = fbm(x / Q[0] * 26, y / Q[0] * 26, z / Q[0] * 26, 5, 4, .85); jb = hblr * np.exp(-.5 * (z / (.45 * r + 1e-9))**2 / .5) * a / (1 + a**4) * np.exp(5. * n3 - 2)
                    I[0] += Tt[0] * jb * st; I[1] += Tt[1] * jb * .30 * st; I[2] += Tt[2] * jb * .48 * st
                if l < b <= l + st: aft[0] = Tt[0]; aft[1] = Tt[1]; aft[2] = Tt[2]
                l += st; n += 1
                if Tt[0] < 1e-4: break
            for c in range(3): out[iy, ix, c] = I[c]; out[iy, ix, 3 + c] = Tt[c]
            out[iy, ix, 6] = n
    return out


def centre_lnu(lum, um):
    """Thin disc plus corona, seen face-on: L_nu ~ nu^(-0.3) in the visible with nu L_nu(0.54 um) = L/9 (PRIOR)."""
    n = C_ / (np.asarray(um) * 1e-4); n0 = C_ / .54e-4; return lum / 9 / n0 * (n / n0)**-.3


_C = {}
def cached(Q, r0, r1, grid, t):
    k = (Q.tobytes(), tuple(grid), t)
    if k not in _C: _C.clear(); _C[k] = table(Q, r0, r1, grid[2], grid[1], grid[0], t)
    return _C[k]


def nucleus(w, h, inc, half, lum=1e45, tauv=55., open_=48., wind=.16, rough=1., seed=3, ss=2, t=0., az=20., ir=False, dist=None, grid=(420, 220, 170)):
    """Picture of the inner parsecs. inc: degrees from the axis. Returns linear I_nu, transmission, and the depth to the centre."""
    rd = .4 * np.sqrt(lum / 1e45); Q = np.array([rd, tauv, np.radians(open_), wind, rough, seed], float); r0, r1 = .3 * rd, 34 * rd; o = cached(Q, r0, r1, grid, t); i, a = np.radians(inc), np.radians(az); e = np.array([np.sin(i) * np.cos(a), np.sin(i) * np.sin(a), np.cos(i)]); dist = dist or 14 * half; f = -e; r = unit(np.cross(f, [0, 0, 1.] if inc > .1 else [0, 1., 0])); u = np.cross(r, f); k = half / dist
    bands, kap = (WI, KI) if ir else (WV, KV); m = march(w * ss, h * ss, e * dist, f, r * k, u * k * h / w, 0, Q, o, r0, r1, lum, t, 1, bands, kap, ir, centre_lnu(lum, bands), 0. if ir else .012 * lum / 9 / 5.5e14 / (4 * np.pi) / (.35 * rd * PC)**2 / (.35 * rd))
    tc = look(o, r0, r1, *(e * r1 * .98)); return m.reshape(h, ss, w, ss, 7).mean((1, 3)), tc, rd, o


# --- the galaxy's own gas in the light of the nucleus ------------------------------------------------
@njit(**FM)
def disc_gas(x, y, z, sd):
    """Hydrogen per cm3 in a galaxy disc (kpc), arms and holes, and a thin ragged halo of lifted gas."""
    r = np.sqrt(x * x + y * y) + 1e-6; phi = np.arctan2(y, x); wp = gnoise3(.55 * x, .55 * y, .8 * z, sd); zz = z - .10 * wp[0] * r * .35; n = fbm(1.6 * x + wp[4], 1.6 * y + wp[8], 3.2 * zz, sd + 5, 7, .64); arm = np.cos(2 * phi - 5.2 * np.log(r + .25) + 1.2 * wp[0]); hz = .055 + .022 * r
    d = 4.2 * np.exp(-r / 4.2) * (1 - .75 * np.exp(-(r / .5)**2)) * np.exp(-.5 * (zz / hz)**2) * np.exp(3.3 * n + 1.5 * arm - 1.5); hal = .16 * np.exp(-abs(z) / 1.5 - r / 4.5) * np.exp(3.6 * fbm(.9 * x, .9 * y, .9 * z + 4, sd + 40, 7, .64) - .6); return d + hal


@njit(parallel=True, **FM)
def ion_table(mask, q0, r1, nr, sd, rot):
    """Photons left (share) along each direction after the gas on the way has recombined and dust has absorbed. mask: escape through the torus, by direction."""
    nf, nt = mask.shape; o = np.zeros((nf, nt, nr), np.float32); dr = r1 / nr
    for i in prange(nf):
        ph = (i + .5) / nf * 2 * np.pi; c, s = np.cos(ph), np.sin(ph)
        for j in range(nt):
            mu = (j + .5) / nt * 2 - 1; st = np.sqrt(1 - mu * mu); a = mask[i, j]; X, Y, Z = st * c, st * s, mu; x = rot[0, 0] * X + rot[0, 1] * Y + rot[0, 2] * Z; y = rot[1, 0] * X + rot[1, 1] * Y + rot[1, 2] * Z; z = rot[2, 0] * X + rot[2, 1] * Y + rot[2, 2] * Z
            for k in range(nr):
                r = (k + .5) * dr; n = disc_gas(r * x, r * y, r * z, sd); fill = 12.; a -= 2.6e-13 * n * n * fill * 4 * np.pi * (r * 3.0857e21)**2 * dr * 3.0857e21 / q0; a *= np.exp(-n * dr * 3.0857e21 * 1.0e-21 * .5) ; a = max(a, 0.); o[i, j, k] = a
    return o


@njit(parallel=True, **FM)
def gal_march(w, h, eye, fwd, right, up, o, r1, sd, rot, q0, seed):
    """Channels: starlight R G B (relative), then hydrogen-alpha, doubly ionised oxygen in erg/s/cm2/sr. Dust reddens all of it."""
    out = np.zeros((h, w, 5)); nf, nt, nr = o.shape; kd = np.array([.80, 1., 1.27]); st0 = np.array([1.12, 1., .72]); st1 = np.array([.80, 1., 1.25])
    for irw in prange(h):
        iy = rowof(irw, h); T = np.zeros(3)
        for ix in range(w):
            sx, sy = (ix + .5) / w * 2 - 1, 1 - (iy + .5) / h * 2; ox, oy, oz = eye[0] + sx * right[0] + sy * up[0], eye[1] + sx * right[1] + sy * up[1], eye[2] + sx * right[2] + sy * up[2]; dx, dy, dz = fwd[0], fwd[1], fwd[2]; b = -(ox * dx + oy * dy + oz * dz); q = r1 * r1 * 1.9 - (ox * ox + oy * oy + oz * oz - b * b); T[:] = 1
            if q <= 0: continue
            l = b - np.sqrt(q); l1 = b + np.sqrt(q); first = True
            while l < l1:
                x, y, z = ox + l * dx, oy + l * dy, oz + l * dz; az = abs(z); st = min(max(.022, .30 * (az - .25)), .16); st = st * rnd(ix, iy, seed) + 1e-4 if first else st; first = False
                n = disc_gas(x, y, z, sd); r = np.sqrt(x * x + y * y + z * z); rh = np.sqrt(x * x + y * y); old = 1.6 * np.exp(-rh / 2.6) * np.exp(-az / .28) + 14 * (1 + (r / .18)**2)**-1.35; yng = .55 * np.exp(-rh / 3.6) * np.exp(-az / .09) * min(n, 6.)**1.2 * .25
                X = rot[0, 0] * x + rot[1, 0] * y + rot[2, 0] * z; Y = rot[0, 1] * x + rot[1, 1] * y + rot[2, 1] * z; Z = rot[0, 2] * x + rot[1, 2] * y + rot[2, 2] * z; k = r / r1 * nr - .5; ion = 0.
                if r < r1:
                    a = (np.arctan2(Y, X) / (2 * np.pi)) % 1. * nf - .5; j = min(max((Z / max(r, 1e-6) + 1) * .5 * nt - .5, 0.), nt - 1.001); k = min(max(k, 0.), nr - 1.001); i0 = int(np.floor(a)); fi = a - i0; j0, k0 = int(j), int(k); fj, fk = j - j0, k - k0
                    for di in range(2):
                        for dj in range(2):
                            for dk in range(2): ion += (fi if di else 1 - fi) * (fj if dj else 1 - fj) * (fk if dk else 1 - fk) * o[(i0 + di) % nf, j0 + dj, k0 + dk]
                U = q0 * ion / (4 * np.pi * (max(r, .05) * 3.0857e21)**2 * max(n * 5, .01) * 3e10); on = ion / (ion + .03); ha = 3.56e-25 * n * n * 12. * on * 3.0857e21 / (4 * np.pi); o3 = ha * 5.2 * (U / 2.5e-2)**1.1 / (1 + (U / 2.5e-2)**1.1) * 1.0
                for c in range(3): e = np.exp(-n * 1.05 * kd[c] * st * 1.4); out[iy, ix, c] += T[c] * (old * st0[c] + yng * st1[c]) * st * .5 * (1 + e); T[c] *= e
                out[iy, ix, 3] += T[0] * ha * st; out[iy, ix, 4] += T[1] * o3 * st; l += st
    return out


def ion_cone(w, h, half, inc_disc=62., tilt=58., spin=74., q0=8e55, seed=7, ss=2, mask_kw={}, grid=(360, 180)):
    """The nucleus shines out of its torus into the disc. tilt: angle between the torus axis and the galaxy's axis."""
    Q = np.array([.4, 90., np.radians(33.), .10, 1., 3.]); tb = table(Q, .12, 13.6, 120, grid[1], grid[0], 0.)[:, :, -1]; mu = np.abs((np.arange(grid[1]) + .5) / grid[1] * 2 - 1); mask = np.exp(-1.2 * tb) * (2 * mu * (1 + 2 * mu) / 3 * 1.0)[None]
    a, b = np.radians(tilt), np.radians(spin); rot = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]]) @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    r1 = 1.7 * half; o = ion_table(mask, q0, r1, 260, seed, rot); i = np.radians(inc_disc); e = np.array([np.sin(i), 0, np.cos(i)]); f = -e; r = unit(np.cross(f, [0, 0, 1.])); u = np.cross(r, f); m = gal_march(w * ss, h * ss, e * 40, f, r * half, u * half * h / w, o, r1, seed, rot, q0, 1); return m.reshape(h, ss, w, ss, 5).mean((1, 3)), mask
