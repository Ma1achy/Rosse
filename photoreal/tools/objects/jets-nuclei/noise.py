"""Seeded gradient noise with exact derivatives, and the flux-tube field built from it. Numba, no state."""
import numpy as np
from numba import njit

FM = dict(fastmath=True, cache=True, nogil=True, error_model='numpy')
M32 = 0xffffffff


@njit(inline='always', **FM)
def ihash(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & M32
    h = ((h ^ (h >> 15)) * 2246822519) & M32; h = ((h ^ (h >> 13)) * 3266489917) & M32
    return h ^ (h >> 16)


@njit(inline='always', **FM)
def rnd(i, j, s): return ihash(i, j, 77, s) * (1. / 4294967296.)


@njit(**FM)
def gnoise(x, y, z, s):
    """Gradient noise and its three derivatives. RMS about 0.29, zero mean, C2 continuous."""
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z); i, j, k = int(fx), int(fy), int(fz); x -= fx; y -= fy; z -= fz
    u, v, w = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10), z * z * z * (z * (z * 6 - 15) + 10)
    du, dv, dw = 30 * x * x * (x - 1)**2, 30 * y * y * (y - 1)**2, 30 * z * z * (z - 1)**2
    n = 0.; gx = 0.; gy = 0.; gz = 0.
    for c in range(8):
        a, b, d = c & 1, (c >> 1) & 1, c >> 2; h = ihash(i + a, j + b, k + d, s)
        px = ((h & 1023) - 511.5) * (1.6 / 511.5); py = (((h >> 10) & 1023) - 511.5) * (1.6 / 511.5); pz = (((h >> 20) & 1023) - 511.5) * (1.6 / 511.5)
        wx, dx = (u, du) if a else (1 - u, -du); wy, dy = (v, dv) if b else (1 - v, -dv); wz, dz = (w, dw) if d else (1 - w, -dw)
        q = px * (x - a) + py * (y - b) + pz * (z - d); W = wx * wy * wz
        n += W * q; gx += W * px + dx * wy * wz * q; gy += W * py + wx * dy * wz * q; gz += W * pz + wx * wy * dz * q
    return n, gx, gy, gz


@njit(**FM)
def fbm(x, y, z, s, octaves, gain):
    n = 0.; a = 1.; t = 0.
    for o in range(octaves):
        n += a * gnoise(x, y, z, s + o * 17)[0]; t += a * a; a *= gain
        x, y, z = 1.21 * x + 1.67 * y + .31 * z + 3.7, -1.55 * x + 1.33 * y + .52 * z + 1.9, .31 * x - .72 * y + 1.96 * z + 7.1
    return n / np.sqrt(t)


_g = np.random.default_rng(20261223); _v = _g.normal(size=(1024, 3, 3)); GR = (_v / np.linalg.norm(_v, axis=-1, keepdims=True) * 1.6).reshape(1024, 9)


@njit(**FM)
def gnoise3(x, y, z, s):
    """Three independent gradient noises that share their corner weights, with all derivatives: (n, dx, dy, dz) x 3.
    One hash and one row of a 1024-row table per corner, so it costs little more than one noise."""
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z); i, j, k = int(fx), int(fy), int(fz); x -= fx; y -= fy; z -= fz
    u, v, w = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10), z * z * z * (z * (z * 6 - 15) + 10)
    du, dv, dw = 30 * x * x * (x - 1)**2, 30 * y * y * (y - 1)**2, 30 * z * z * (z - 1)**2
    a0 = a1 = a2 = a3 = b0 = b1 = b2 = b3 = c0 = c1 = c2 = c3 = 0.
    for c in range(8):
        a, b, d = c & 1, (c >> 1) & 1, c >> 2; r = GR[ihash(i + a, j + b, k + d, s) & 1023]
        wx, dx = (u, du) if a else (1 - u, -du); wy, dy = (v, dv) if b else (1 - v, -dv); wz, dz = (w, dw) if d else (1 - w, -dw)
        X, Y, Z = x - a, y - b, z - d; W = wx * wy * wz; gx, gy, gz = dx * wy * wz, wx * dy * wz, wx * wy * dz
        q = r[0] * X + r[1] * Y + r[2] * Z; a0 += W * q; a1 += W * r[0] + gx * q; a2 += W * r[1] + gy * q; a3 += W * r[2] + gz * q
        q = r[3] * X + r[4] * Y + r[5] * Z; b0 += W * q; b1 += W * r[3] + gx * q; b2 += W * r[4] + gy * q; b3 += W * r[5] + gz * q
        q = r[6] * X + r[7] * Y + r[8] * Z; c0 += W * q; c1 += W * r[6] + gx * q; c2 += W * r[7] + gy * q; c3 += W * r[8] + gz * q
    return a0, a1, a2, a3, b0, b1, b2, b3, c0, c1, c2, c3


@njit(**FM)
def warp(u0, u1, u2, s, amp):
    """u + amp * (three noises), and the Jacobian of that map, row major."""
    g = gnoise3(u0, u1, u2, s)
    return (u0 + amp * g[0], u1 + amp * g[4], u2 + amp * g[8],
            1 + amp * g[1], amp * g[2], amp * g[3], amp * g[5], 1 + amp * g[6], amp * g[7], amp * g[9], amp * g[10], 1 + amp * g[11])


@njit(**FM)
def tubes(u0, u1, u2, s, level, sig, spread):
    """Magnetic flux tubes. psi1 and psi2 are noises; B = f(psi1, psi2) grad psi1 x grad psi2, so div B = 0 for any f and
    field lines lie along both level sets. f is one peak per cell of the (psi1, psi2) plane with a log-normal strength of
    its own, which gives bundles of threads with intermittent strength. Returns B in u space, unit rms order.
    Bringing B back to x space needs the cofactor of du/dx: see `field.push`."""
    a0, a1, a2, a3, b0, b1, b2, b3, _, _, _, _ = gnoise3(u0, u1, u2, s)
    p, q = a0 / level, b0 / level; i, j = np.floor(p), np.floor(q); p -= i + .5; q -= j + .5; ii, jj = int(i), int(j)
    p -= .30 * (rnd(ii, jj, s + 1) - .5); q -= .30 * (rnd(ii, jj, s + 2) - .5)
    r2 = (p * p + q * q) / (sig * sig); e = 1 - 4 * (p * p + q * q) * .9
    if e <= 0: return 0., 0., 0.
    f = np.exp(-.5 * r2) * e * e * np.exp(spread * 2.2 * (rnd(ii, jj, s + 3) + rnd(ii, jj, s + 4) + rnd(ii, jj, s + 6) - 1.5))
    return f * (a2 * b3 - a3 * b2), f * (a3 * b1 - a1 * b3), f * (a1 * b2 - a2 * b1)
