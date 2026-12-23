"""CPU march of one galaxy from the engine's own tables (export.ts): a picture in seconds where software WebGPU takes minutes.

    python3 tools/galaxy-real/preview.py DIR ID OUT.npy [--incl 20] [--az 18] [--width 1600] [--height 1000] [--fov 34] [--bands opt] [--gamer lines|surfaces] [--nodust]

--fov: picture width in kpc. Writes linear light (3, h, w) in nMgy per pixel, before any telescope. Same laws as stellar-field.wgsl,
dust-density.wgsl, vt-sample.wgsl and dust-field.wgsl for one undistorted galaxy: absorption only (no scattered light), no named clouds,
no bubble. Young groups and ionised regions are drawn one by one at the picture's own resolution, each behind the dust above it.
"""
import argparse, json, math, sys, time
import numpy as np
from numba import njit, prange

SECH2 = 1.4426950


class Galaxy:
    def __init__(self, folder, name):
        self.meta = json.load(open(f'{folder}/{name}.json'))
        self.data = np.fromfile(f'{folder}/{name}.bin', '<f4').astype(np.float64)

    def get(self, name):
        a = self.meta['arrays'][name]
        return self.data[a['at']:a['at'] + int(np.prod(a['shape']))].reshape(a['shape'])

    def has(self, name): return name in self.meta['arrays']


# ------------------------------------------------------------------ GAMER (dust-field.wgsl)
@njit(inline='always')
def _grad(h, x, y, z):
    q = ((h >> np.uint32(2)) * np.uint32(0x55555556)) & np.uint32(0xffffffff)
    a = y if q >= 0x80000000 else x
    b = y if q < 0x40000000 else z
    return (-a if h & 1 else a) + (-b if h & 2 else b)


@njit(inline='always')
def noise(px, py, pz):
    ix, iy, iz = math.floor(px), math.floor(py), math.floor(pz)
    fx, fy, fz = px - ix, py - iy, pz - iz
    ux, uy, uz = fx**3 * (fx * (fx * 6 - 15) + 10), fy**3 * (fy * (fy * 6 - 15) + 10), fz**3 * (fz * (fz * 6 - 15) + 10)
    M = 0xffffffff
    base = (int(ix) * 0x8da6b343 + int(iy) * 0xd8163841 + int(iz) * 0xcb1ab31f) & M
    out = 0.
    for c in range(8):
        ox, oy, oz = c & 1, (c >> 1) & 1, c >> 2
        h = (base + ox * 0x8da6b343 + oy * 0xd8163841 + oz * 0xcb1ab31f) & M
        h = ((h ^ (h >> 16)) * 0x7feb352d) & M
        h = ((h ^ (h >> 15)) * 0x846ca68b) & M
        h = h ^ (h >> 16)
        w = (ux if ox else 1 - ux) * (uy if oy else 1 - uy) * (uz if oz else 1 - uz)
        r = ((h >> 2) * 0x55555556) & M
        x, y, z = fx - ox, fy - oy, fz - oz
        a = y if r >= 0x80000000 else x
        b = y if r < 0x40000000 else z
        out += w * ((-a if h & 1 else a) + (-b if h & 2 else b))
    return out


@njit(inline='always')
def smooth(a, b, x):
    t = min(1., max(0., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


@njit(inline='always')
def lut_read(lut, band, r, su):
    n = lut.shape[1]
    x = min(n - 1., max(0., math.sqrt(min(r, 8.) / 8.) * n - .5)); i = min(n - 2, int(x)); f = x - i
    y = min(1., max(0., su)) * (n - 1); j = min(n - 2, int(y)); g = y - j
    a = lut[band, j, i] + f * (lut[band, j, i + 1] - lut[band, j, i])
    b = lut[band, j + 1, i] + f * (lut[band, j + 1, i + 1] - lut[band, j + 1, i])
    return a + g * (b - a)


@njit(inline='always')
def shear_at(turn, smax, r):
    u = min(math.sqrt(max(r, 0.) / smax) * 15, 15.); i = min(int(u), 14)
    a, b = turn[i], turn[i + 1]
    return a + (b - a) * min(u - i, 1.), .5 * u * abs(b - a)


@njit
def gamer(field, octv, lut, turn, smax, x, y, z, r, fp, lines):
    """dust_field: the unit-mean multiplier at a footprint, all bands (0) and the first alone (1)."""
    top, ratio, sh, vert, core = field[0], field[1], field[2], field[3], field[5]
    drive, small = field[6], field[7]
    ang, strain = shear_at(turn, smax, r)
    ang *= sh; strain *= sh
    phi = large = 0.
    mx = my = mz = 0.
    f = 1. / top
    for b in range(4):
        freq0 = f
        s0 = s1 = d0 = d1 = u0 = u1 = 0.
        seen = False
        for j in range(4):
            k = 4 * b + j
            age = max(f * top, 1.) ** (-2 / 3)
            g = strain * age
            stretch = max(.5 * (abs(g) + math.sqrt(4 + g * g)), vert)
            ak = field[12 + k]
            if b == 0 and r < drive:
                ak *= 1 - smooth(1., 2., 1. / (max(small + (1 - small) * r / drive, .25) * f * top))
            w = 1 - smooth(.25, .5, fp * (1.2 if b else 1.) * stretch * f)
            own = ((j ^ (j >> 1)) & 1) if lines else 0
            if own: d1 += ak * ak; u1 += (1 - w * w) * ak * ak
            else: d0 += ak * ak; u0 += (1 - w * w) * ak * ak
            if w > 0:
                seen = True
                c, s = math.cos(ang * age), math.sin(ang * age)
                qx, qy, qz = (c * x - s * y + mx) * f, (s * x + c * y + my) * f, (z * vert + mz) * f
                R = octv[k]
                n = w * ak * noise(R[0] * qx + R[1] * qy + R[2] * qz + 17 * R[10] + 31 * field[8],
                                   R[3] * qx + R[4] * qy + R[5] * qz + 17 * R[11] + 31 * field[9],
                                   R[6] * qx + R[7] * qy + R[8] * qz + 17 * R[12] + 31 * field[10])
                if own: s1 += n
                else: s0 += n
            f *= ratio * octv[k, 9]
        if not seen: break
        z0 = s0 / math.sqrt(d0) / .27
        if lines:
            z1 = s1 / math.sqrt(d1) / .27
            zr = math.hypot(z0, z1); su = min(1., math.sqrt(.5 * (u0 / d0 + u1 / d1)))
        else:
            z1 = 0.; zr = abs(z0); su = min(1., math.sqrt(u0 / d0))
        phi += lut_read(lut, b, zr, su)
        mx += (.36 * z0 + .8 * z1) * .03 / freq0; my += (.48 * z0 - .6 * z1) * .03 / freq0; mz += .8 * z0 * .03 / freq0
        if b == 0: large = phi
    return math.exp(phi), math.exp(large)


# ------------------------------------------------------------------ maps
@njit(inline='always')
def bilinear(m, u, v, out):
    nr, nphi = m.shape[0], m.shape[1]
    x = min(max(u * nr - .5, 0.), nr - 1.); y = v * nphi - .5
    i = min(int(x), nr - 2); j = math.floor(y); fx, fy = x - i, y - j
    j0 = int(j) % nphi; j1 = (j0 + 1) % nphi
    for c in range(4):
        out[c] = (m[i, j0, c] * (1 - fy) + m[i, j1, c] * fy) * (1 - fx) + (m[i + 1, j0, c] * (1 - fy) + m[i + 1, j1, c] * fy) * fx


@njit(inline='always')
def plane(m, x, y, box, out):
    n = m.shape[0]
    u = min(max((x / box + 1) * n / 2 - .5, 0.), n - 1.001); v = min(max((y / box + 1) * n / 2 - .5, 0.), n - 1.001)
    i, j = int(u), int(v); f, g = u - i, v - j
    for c in range(m.shape[2]):
        out[c] = (m[j, i, c] * (1 - f) + m[j, i + 1, c] * f) * (1 - g) + (m[j + 1, i, c] * (1 - f) + m[j + 1, i + 1, c] * f) * g


@njit(inline='always')
def sech2(d, h):
    rate = 1.813799364 / h; e = math.exp(-min(abs(d) * rate, 700.))
    return rate * e / (1 + e) ** 2


@njit(inline='always')
def sheet(z, h, dz):
    """Mean over dz of sech^2(z / h) / (2 h)."""
    a, b = (z - dz / 2) / h, (z + dz / 2) / h
    if abs(z) > 20 * h + dz: return 0.
    return .5 * (math.tanh(b) - math.tanh(a)) / dz


@njit
def spheroid(P, x, y, z, voxel, dz):
    """Bulge, halo and bar densities (stellar-field.wgsl)."""
    cb, sb, barz, barw, re0, bflat, bn, boxy = P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7]
    u, v = x * cb + y * sb, -x * sb + y * cb
    s = max(.015, re0 / 1.678); R2 = x * x + y * y
    bulge = 0.
    if boxy > 0:
        e = 1 + .26 * boxy; p, q = u / e / s, v * e / s; l = math.hypot(p, q)
        bx = l + (math.sqrt(math.hypot(p * p, q * q)) - l) * boxy
        height = max(.005, 2 * s * bflat * (1 - .25 * boxy))
        split = boxy * 1.85 * s * math.tanh(min(10., l * l)) * math.exp(-.012 * bx * bx)
        bulge += boxy * math.exp(-bx) * .5 * (sheet(z - split / 2, height, dz) + sheet(z + split / 2, height, dz)) / ((6.283185 + 1.133115 * boxy) * s * s)
    if boxy < 1:
        re, flat = max(.025, re0), max(.2, bflat)
        rb = max(.35 * voxel, math.sqrt(R2 + (z / flat) ** 2)) / re
        bulge += (1 - boxy) * max(P[18] * math.exp(-P[16] * rb ** (1 / bn) - P[17] * math.log(rb)) - P[20 + 3072 + 3], 0.) / (flat * re**3)
    h0, h1, h2 = P[3092], P[3093], P[3094]
    rh = max(.35 * voxel, math.sqrt(R2 + (z / h1) ** 2)) / h0
    halo = max(P[3098] * math.exp(-P[3096] * rh ** (1 / h2) - P[3097] * math.log(rh)) - P[3099], 0.) / (h1 * h0**3)
    bar = 0.
    major, minor = max(.04, barz), max(.025, barw); uu = abs(u) / major
    if uu < 1:
        e = uu**2.7 + (abs(v) / minor) ** 2.7
        if e < 1:
            hz = (.72 + (.4 - .72) * boxy) * SECH2 * max(.01, P[11])
            lobe = .25 * major * boxy * math.tanh(min(10., R2 / (s * s))) * math.exp(-4 * uu * uu)
            bar = (math.exp(-2.904 * max(e, 1e-12) ** .514403) - .0548) * .5 * (sheet(z - lobe / 2, hz, dz) + sheet(z + lobe / 2, hz, dz)) / (.65276 * major * minor)
    return bulge, halo, bar


@njit(parallel=True, fastmath=True)
def disc_map(P, n, box, shape_x):
    """stellar_disc_surface on n x n texels: stars over 1 Gyr, and of 100 Myr to 1 Gyr."""
    out = np.zeros((n, n, 2)); arms = P[8]; count = int(math.ceil(arms)); m = max(arms, 1.)
    for j in prange(n):
        y = (j + .5) * 2 * box / n - box
        for i in range(n):
            x = (i + .5) * 2 * box / n - box; r = math.hypot(x, y)
            u = min(254.999, r * 64); k = int(u); f = u - k; ang = math.atan2(y, x); ridge = 0.
            a, b = 20 + 12 * k, 20 + 12 * (k + 1)
            for q in range(count):
                t = P[a + q] + f * (P[b + q] - P[a + q]); d = (t - ang) * .15915494 + .5; d -= math.floor(d)
                ridge = max(ridge, math.exp(1.5 * (math.cos(6.283185 * min(abs(d - .5) * m, .5)) - 1)) * smooth(q, q + 1, arms))
            u = min(max(r * 64 - .5, 0.), 254.999); k = int(u); f = u - k; a, b = 20 + 12 * k, 20 + 12 * (k + 1)
            start = .12 + (P[2] - .12) * shape_x; live = min(1., arms) * smooth(.7 * start, start + .22, r)
            for c in range(2):
                w = P[a + 8 + c] + f * (P[b + 8 + c] - P[a + 8 + c]); deep = P[a + 10 + c] + f * (P[b + 10 + c] - P[a + 10 + c])
                out[j, i, c] = math.exp(-r / .55) * w * (1 + (ridge / .367425 - 1) * deep * live)
    return out


@njit(parallel=True, fastmath=True)
def march(P, light, kext, gp, gmap, gaux, field, octv, lut, turn, smax, calm0, loss, layers, smap, skirt, box, cam, w, h, pix, incl, dust, lines, hii, dig):
    img = np.zeros((3, h, w)); front = np.zeros((h, w)); total = np.zeros((h, w))
    ex, ey, ed = cam[0], cam[1], cam[2]
    r0, ln = gp[0], gp[1]; hthin = max(.01, P[11]); cosi = abs(ed[2]); reach = 5.2
    for j in prange(h):
        m, a = np.zeros(4), np.zeros(4); lay = np.zeros(4); s2 = np.zeros(2); sk = np.zeros(skirt.shape[2])
        rng = (j * 7919 + 13) & 0x7fffffff
        for i in range(w):
            rng = (rng * 1103515245 + 12345) & 0x7fffffff
            sx, sy = (i + .5 - w / 2) * pix, (h / 2 - j - .5) * pix
            px, py, pz = ex[0] * sx + ey[0] * sy, ex[1] * sx + ey[1] * sy, ex[2] * sx + ey[2] * sy
            b = px * ed[0] + py * ed[1] + pz * ed[2]
            half2 = reach * reach - (px * px + py * py + pz * pz - b * b)
            if half2 <= 0: continue
            t, end = -b - math.sqrt(half2), -b + math.sqrt(half2)
            tau, passed = 0., False
            jitter = rng / 0x7fffffff
            while t < end:
                zq = pz + t * ed[2]; Rq = math.hypot(px + t * ed[0], py + t * ed[1])
                near = .22 * (abs(zq) + .035) / max(cosi, 1e-3); hub = .12 * (math.sqrt(Rq * Rq + zq * zq) + .02)
                step = min(max(min(near, hub, .03 + .12 * abs(zq)), .4 * pix), end - t + 1e-9)
                # never stride over the plane
                tc = t + step * (jitter if tau == 0. else .5)
                x, y, z = px + tc * ed[0], py + tc * ed[1], pz + tc * ed[2]
                r = math.hypot(x, y); dz = step * cosi + pix * math.sqrt(max(0., 1 - cosi * cosi))
                bu, ha, ba = spheroid(P, x, y, z, max(pix, .5 * step), dz)
                j0 = light[0, 0] * bu + light[1, 0] * ha + light[2, 0] * ba
                j1 = light[0, 1] * bu + light[1, 1] * ha + light[2, 1] * ba
                j2 = light[0, 2] * bu + light[1, 2] * ha + light[2, 2] * ba
                rho = 0.
                if abs(z) < 1.2 and r < box * .98:
                    thick = math.exp(-r / .423) * sheet(z, 2.15 * SECH2 * hthin, dz) / (6.283185 * .423**2)
                    plane(smap, x, y, box, s2); plane(layers, x, y, box, lay)
                    old = s2[0] * sheet(z - lay[1], .68 * SECH2 * hthin, dz); mid = s2[1] * sheet(z - lay[1], lay[3], dz)
                    plane(skirt, x, y, box, sk); yg = sk[0] * sheet(z - lay[0], lay[2], dz)
                    j0 += light[4, 0] * thick + light[3, 0] * old + light[6, 0] * mid + light[7, 0] * yg
                    j1 += light[4, 1] * thick + light[3, 1] * old + light[6, 1] * mid + light[7, 1] * yg
                    j2 += light[4, 2] * thick + light[3, 2] * old + light[6, 2] * mid + light[7, 2] * yg
                    if dust and r > r0:
                        u = math.log(r / r0) / ln
                        if u < 1:
                            q = min(max(u * 64 - .5, 0.), 63.); k = min(int(q), 62); f = q - k; o = 16 + 8 * k
                            hh = gp[o:o + 4] + f * (gp[o + 8:o + 12] - gp[o:o + 4])
                            v = (math.atan2(y, x) - hh[3]) / 6.283185307; v -= math.floor(v)
                            bilinear(gaux, u, v, a); d = z - a[0]
                            if abs(d) < 8 * hh[2] + 2 * gp[12]:
                                bilinear(gmap, u, v, m)
                                lh = sheet(d, hh[0] / .9068997, dz); lc = sheet(d, hh[1] / .9068997, dz); lw = sheet(d, hh[2] / .9068997, dz)
                                edge = min(1., (1 - u) * 512)
                                lift = m[3] * math.exp(-abs(d) / gp[12]) / (2 * gp[12])
                                if (m[0] + a[3]) * lh + m[1] * lc + m[2] * lw + lift > 1e-4:
                                    full, first = gamer(field, octv, lut, turn, smax, x, y, d, r, pix, lines)
                                    calm = calm0 * math.exp(-loss * a[2])
                                    rho = (((m[0] + a[3]) * lh + m[1] * lc + lift) * full + m[2] * lw * (full + (first - full) * calm)) * edge
                                g = dig * a[1] * math.exp(-abs(d) / gp[14]) / (2 * gp[14]) * edge
                                j0 += hii[0] * g; j1 += hii[1] * g; j2 += hii[2] * g
                dt = rho * step
                for c in range(3):
                    e = kext[c] * dt
                    src = j0 if c == 0 else (j1 if c == 1 else j2)
                    img[c, j, i] += src * step * math.exp(-kext[c] * tau) * ((1 - math.exp(-e)) / e if e > 1e-6 else 1.)
                if not passed and (pz + (t + step) * ed[2]) * zq <= 0: front[j, i] = tau + .5 * dt; passed = True
                tau += dt; t += step
                if tau * min(kext[0], kext[1], kext[2]) > 9: break
            total[j, i] = tau
            if not passed: front[j, i] = tau
    return img, front, total


@njit(parallel=True, fastmath=True)
def lay_blobs(rows, flux, w, h, front, total, kext):
    """Gaussians (x, y, sigma px, share of the dust in front 0..1) added at the picture's resolution."""
    bands = np.zeros((3, h, w))
    for c in prange(3):
        for n in range(rows.shape[0]):
            x, y, s, side = rows[n, 0], rows[n, 1], max(rows[n, 2], .45), rows[n, 3]
            if x < -3 * s or y < -3 * s or x > w + 3 * s or y > h + 3 * s or flux[n, c] <= 0: continue
            reach = 3.2 * s; i0, i1 = max(0, int(x - reach)), min(w - 1, int(x + reach)); j0, j1 = max(0, int(y - reach)), min(h - 1, int(y + reach))
            norm = flux[n, c] / (6.283185 * s * s)
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    q = ((i + .5 - x) ** 2 + (j + .5 - y) ** 2) / (s * s)
                    if q < 10.3: bands[c, j, i] += norm * math.exp(-.5 * q) * math.exp(-kext[c] * (front[j, i] + side * (total[j, i] - front[j, i])))
    return bands


def camera(incl, az, pa=0.):
    """Screen x, screen y and the viewing direction in the galaxy's frame."""
    i, a, p = (math.radians(v) for v in (incl, az, pa))
    d = -np.array([math.sin(i) * math.cos(a), math.sin(i) * math.sin(a), math.cos(i)])
    x = np.array([-math.sin(a), math.cos(a), 0.]); y = np.cross(-d, x); y /= np.linalg.norm(y)
    return np.array([math.cos(p) * x + math.sin(p) * y, -math.sin(p) * x + math.cos(p) * y, d])


def draw(g, incl=20., az=18., w=1600, h=1000, fov=34., bands='opt', lines=True, dust=True, parts=None):
    M = g.meta; k = M['kpcPerUnit']; pix = fov / k / w; box = M['box']; cam = camera(incl, az)
    light = np.array(M['light'][bands]); kext = np.array(M['kExt'][bands]); P = g.get('pattern')
    young = g.get('young'); at = list(M['bands']).index(bands)
    smap = disc_map(P, 2048, box, P[12])
    # the skirt (10 to 100 Myr) as a map; knots one by one
    n = 2048; t = 2 * box / n; skirt = np.zeros((n, n))
    old = young[young[:, 4] > 0]
    ones = np.zeros((n, n))
    blobs = np.column_stack([(old[:, 0] + box) / t, (old[:, 1] + box) / t, np.maximum(old[:, 2] / t, .7), np.zeros(len(old))])
    skirt = lay_blobs(blobs, np.column_stack([old[:, 4]] * 3), n, n, ones, ones, np.zeros(3))[0] / t**2
    gas = g.has('gasMap')
    empty = np.zeros((2, 2, 4))
    gp = g.get('gasParams') if gas else np.zeros(1000)
    region = g.get('regions'); rl = g.get('regionLight')[:, at] if len(region) else np.zeros((0, 2, 3))
    img, front, total = march(P, light, kext, gp, g.get('gasMap') if gas else empty, g.get('gasAux') if gas else empty,
        g.get('field') if gas else np.zeros(32), g.get('octaves') if gas else np.zeros((16, 13)), g.get('lut') if gas else np.zeros((4, 64, 64)),
        g.get('shear') if gas else np.zeros(16), M.get('shearMax', 1.), M.get('calm', 0.), M.get('calmLoss', 0.),
        g.get('layers'), smap, skirt[:, :, None], box, cam, w, h, pix, incl, dust and gas, lines, np.zeros(3), 0.)
    img *= pix**2
    def project(p, s):
        side = np.where(p[:, 2] * -cam[2][2] > 0, .15, .85)
        return np.column_stack([w / 2 + p @ cam[0] / pix, h / 2 - p @ cam[1] / pix, s / pix, side])
    knots = young[young[:, 3] > 0]; kp = np.column_stack([knots[:, 0], knots[:, 1], np.zeros(len(knots))])
    img += lay_blobs(project(kp, knots[:, 2]), knots[:, 3:4] * light[5][None], w, h, front, total, kext)
    if len(region):
        img += lay_blobs(project(region[:, :3], np.cbrt(np.prod(region[:, 3:6], 1))), rl.sum(1), w, h, front, total, kext)
    return img, front, total


if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('folder'); q.add_argument('id'); q.add_argument('out')
    for name, d in dict(incl=20., az=18., width=1600, height=1000, fov=34., bands='opt', gamer='lines').items(): q.add_argument('--' + name, type=type(d), default=d)
    q.add_argument('--nodust', action='store_true'); o = q.parse_args(); t = time.time()
    img, front, total = draw(Galaxy(o.folder, o.id), o.incl, o.az, o.width, o.height, o.fov, o.bands, o.gamer == 'lines', not o.nodust)
    np.save(o.out, img.astype(np.float32)); print(o.out, img.shape, 'sum', img.sum((1, 2)), 'mid tau', float(np.median(total)), f'{time.time() - t:.1f} s')
