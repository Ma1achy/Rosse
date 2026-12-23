"""Constants (cgs), seeded hashing, noise and small helpers shared by every module."""
import numpy as np

H, C, KB, SB = 6.62607e-27, 2.99792458e10, 1.380649e-16, 5.670374e-5
G, MP, ME, EV = 6.6743e-8, 1.67262e-24, 9.10938e-28, 1.602177e-12
SIGMA_T = 6.65246e-25
MSUN, RSUN, LSUN, TSUN = 1.98847e33, 6.957e10, 3.828e33, 5772.0
YR, DAY, AU, PC = 3.15576e7, 86400.0, 1.495979e13, 3.085678e18
GSUN = G * MSUN / RSUN**2

M32 = 0xFFFFFFFF


def pcg3(x, y, z):
    """Integer hash (pcg3d, Jarzynski & Olano 2020) of three uint32 arrays; portable to WGSL u32."""
    x, y, z = (np.asarray(v).astype(np.int64) & M32 for v in (x, y, z))
    x, y, z = ((v * 1664525 + 1013904223) & M32 for v in (x, y, z))
    x = (x + y * z) & M32; y = (y + z * x) & M32; z = (z + x * y) & M32
    x ^= x >> 16; y ^= y >> 16; z ^= z >> 16
    x = (x + y * z) & M32; y = (y + z * x) & M32; z = (z + x * y) & M32
    return x, y, z


def rand3(x, y, z):
    """Three uniform numbers in [0, 1) for an integer address."""
    return tuple(v / 4294967296.0 for v in pcg3(x, y, z))


def rand(seed, *address):
    """One uniform number for a seed and up to any number of integer addresses."""
    a = np.asarray(seed)
    for i, v in enumerate(address):
        a = pcg3(a, v, 7919 * (i + 1))[0]
    return pcg3(a, 17, 91)[1] / 4294967296.0


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-30)


def planck_nu(nu, t):
    """B_nu(T), erg/s/cm2/Hz/sr."""
    x = np.minimum(H * nu / (KB * np.maximum(t, 1.0)), 600)
    return 2 * H * nu**3 / C**2 / np.expm1(x)


def planck_lam_um(um, t):
    return planck_nu(C / (np.asarray(um) * 1e-4), t)


def value_noise(p, seed):
    """Smooth value noise on a 3D lattice, in [-1, 1], mean near zero."""
    i = np.floor(p).astype(np.int64); f = p - i
    w = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.0
    for k in range(8):
        d = np.array([k & 1, (k >> 1) & 1, k >> 2])
        q = i + d
        h = rand3(q[..., 0] + seed * 131, q[..., 1], q[..., 2])[0]
        out = out + h * np.prod(np.where(d == 1, w, 1 - w), axis=-1)
    return 2 * out - 1


def fbm(p, seed, octaves=4, gain=0.5):
    out, a, n = 0.0, 1.0, 0.0
    for o in range(octaves):
        out = out + a * value_noise(p * 2.0**o + 17.3 * o, seed + 101 * o)
        n += a; a *= gain
    return out / n


def worley(p, seed, slot=0):
    """Distance to the nearest and second-nearest jittered lattice point and the nearest point's id hash.
    27 cells: exact for jitter in [0, 1)."""
    i = np.floor(p).astype(np.int64); f = p - i
    f1 = np.full(p.shape[:-1], 9.0); f2 = f1.copy(); cid = np.zeros(p.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                h = rand3(i[..., 0] + dx + 7919 * seed, i[..., 1] + dy + 104729 * slot, i[..., 2] + dz)
                d2 = (dx + h[0] - f[..., 0])**2 + (dy + h[1] - f[..., 1])**2 + (dz + h[2] - f[..., 2])**2
                near = d2 < f1
                f2 = np.where(near, f1, np.minimum(f2, d2))
                cid = np.where(near, (h[0] * 7.13 + h[1] * 3.77 + h[2]) % 1.0, cid)
                f1 = np.where(near, d2, f1)
    return np.sqrt(f1), np.sqrt(f2), cid
