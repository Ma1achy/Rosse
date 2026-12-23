"""Gas lit from inside: first stars, the first bubbles, quasar halos.

The gas is a block cut from the seeded universe (matter displaced to the moment
asked for, put on a grid), given finer structure by noise, lit by a source, and
marched. Which gas is ionised comes from counting photons along every direction:
photons made against atoms met and recombinations on the way.

APPROXIMATE: gas follows matter; one source dominates; no gas motion except a
given shock; recombination light only (case B), Lyman-alpha without scattering.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import cosmology as co
import film
from noise import fbm, ridge

ALPHA_B = 1.43e-13                     # cm^3/s at 2x10^4 K
KPC = 3.0857e21


@njit(fastmath=True)
def _deposit(x, N, L, w):
    g = np.zeros((N, N, N), np.float32)
    s = N / L
    for i in range(len(x)):
        a, b, c = x[i, 0] * s - 0.5, x[i, 1] * s - 0.5, x[i, 2] * s - 0.5
        i0, j0, k0 = int(np.floor(a)), int(np.floor(b)), int(np.floor(c))
        if i0 < 0 or j0 < 0 or k0 < 0 or i0 >= N - 1 or j0 >= N - 1 or k0 >= N - 1:
            continue
        a, b, c = a - i0, b - j0, c - k0
        for d in range(8):
            u, v, q = d & 1, d >> 1 & 1, d >> 2
            g[i0 + u, j0 + v, k0 + q] += w * (a if u else 1 - a) * (b if v else 1 - b) * (c if q else 1 - c)
    return g


def block(center, L, level, z, seed=1, N=160, sub=3):
    """Overdensity (mean 1) on N^3 cells around a comoving point, box L cMpc."""
    import web
    from scipy.ndimage import gaussian_filter
    h = web.spacing(level)
    D, D2 = float(co.growth(z)), float(co.growth2(z))
    # follow the bulk motion so that the right matter fills the box
    lo = np.floor((np.array(center) - 0.5 * L) / h).astype(int)
    q = np.array(center, float)
    f = web.linear([int(np.floor(c / h)) - 2 for c in q], [5] * 3, level, seed)
    shift = f[1:].mean((1, 2, 3)) * D
    m = int(np.ceil(1.7 * L / h)) + 4
    lo = np.floor((np.array(center) - shift) / h).astype(int) - m // 2
    f = web.linear(lo.tolist(), [m] * 3, level, seed)
    r = sub
    W = [web._lagrange((int(lo[c]) + 3) * r, (m - 6) * r, r, int(lo[c]), m) for c in range(3)]
    up = [np.einsum("ai,ijk,bj,ck->abc", W[0], v, W[1], W[2], optimize=True) for v in f[1:]]
    g = [((lo[c] + 3) * r + np.arange((m - 6) * r)) * h / r for c in range(3)]
    x = np.stack([(g[c].reshape([-1 if k == c else 1 for k in range(3)]) + D * up[c] - center[c] + L / 2).ravel() for c in range(3)], 1)
    rho = _deposit(x.astype(np.float32), N, L, (h / r) ** 3 / (L / N) ** 3)
    return np.maximum(gaussian_filter(rho, 0.9), 0.02)


@njit(fastmath=True)
def _tri(g, x, y, z):
    N = g.shape[0]
    x = min(max(x * N - 0.5, 0.0), N - 1.001)
    y = min(max(y * N - 0.5, 0.0), N - 1.001)
    z = min(max(z * N - 0.5, 0.0), N - 1.001)
    i, j, k = int(x), int(y), int(z)
    x, y, z = x - i, y - j, z - k
    return ((g[i, j, k] * (1 - x) + g[i + 1, j, k] * x) * (1 - y) + (g[i, j + 1, k] * (1 - x) + g[i + 1, j + 1, k] * x) * y) * (1 - z) + (
        (g[i, j, k + 1] * (1 - x) + g[i + 1, j, k + 1] * x) * (1 - y) + (g[i, j + 1, k + 1] * (1 - x) + g[i + 1, j + 1, k + 1] * x) * y) * z


@njit(fastmath=True)
def _gas(g, x, y, z, src, core, det, seed, oc):
    """Density with detail: threads and clumps finer than the block's cells."""
    d = _tri(g, x, y, z)
    if core[0] > 0:
        r = np.sqrt((x - src[0]) ** 2 + (y - src[1]) ** 2 + (z - src[2]) ** 2)
        d += core[0] / (1 + (r / core[1]) ** 2) ** core[2]
        if core[3] > 0:                        # swept shell
            d *= 1 - 0.85 * np.exp(-((r / core[3]) ** 6))
            d += core[4] * np.exp(-(((r - core[3]) / (0.10 * core[3])) ** 2))
    if det[0] > 0:
        k = det[1]
        n = fbm(x * k, y * k, z * k, seed, oc, 0.60)
        t = ridge(x * k * 1.6, y * k * 1.6, z * k * 1.6, seed + 30, oc, 0.62)
        d *= np.exp(det[0] * n - 0.5 * det[0] ** 2) * (0.45 + 2.2 * t * t)
    return d


@njit(parallel=True, fastmath=True)
def _fronts(g, src, core, det, seed, n0, L_cm, Q, t, clump, na, nb, axis, cosb):
    """Radius (box units) reached by the light in each direction."""
    out = np.zeros((na, nb))
    for a in prange(na):
        mu = 1 - 2 * (a + 0.5) / na
        s = np.sqrt(1 - mu * mu)
        for b in range(nb):
            p = 2 * np.pi * (b + 0.5) / nb
            d = np.array([s * np.cos(p), s * np.sin(p), mu])
            if cosb < 1.0:
                c = abs((d * axis).sum())
                if c < cosb:
                    continue
            left = Q * t / (4 * np.pi)
            r, dr = 0.0, 0.9 / 700
            while r < 0.9 and left > 0:
                r += dr
                x, y, z = src[0] + r * d[0], src[1] + r * d[1], src[2] + r * d[2]
                if min(x, y, z) < 0 or max(x, y, z) > 1:
                    r = 2.0
                    break
                n = n0 * _gas(g, x, y, z, src, core, det, seed, 2.0)
                left -= n * (1 + clump * n * ALPHA_B * t) * r * r * dr * L_cm**3
            out[a, b] = r
    return out


@njit(parallel=True, fastmath=True)
def _march(g, W, H, eye, R, tanx, src, core, det, seed, front, e_ion, e_neu, e_rim, k_neu, steps, far, axis, cosb, soft, neb_fall):
    img = np.zeros((H, W, 3))
    tr = np.ones((H, W, 3))
    na, nb = front.shape
    for py in prange(H):
        for px in range(W):
            u, v = (2 * (px + 0.5) / W - 1) * tanx, (1 - 2 * (py + 0.5) / H) * tanx * H / W
            d = R[2] + u * R[0] + v * R[1]
            d = d / np.sqrt((d * d).sum())
            t0, t1 = 0.0, far
            for a in range(3):
                if abs(d[a]) > 1e-9:
                    p, q = (0.004 - eye[a]) / d[a], (0.996 - eye[a]) / d[a]
                    t0, t1 = max(t0, min(p, q)), min(t1, max(p, q))
            if t1 <= t0:
                continue
            dt = (t1 - t0) / steps
            jit = ((np.sin(px * 12.9898 + py * 78.233) * 43758.5453) % 1.0 + 1.0) % 1.0
            T = np.ones(3)
            c = np.zeros(3)
            for i in range(steps):
                t = t0 + (i + jit) * dt
                x, y, z = eye[0] + t * d[0], eye[1] + t * d[1], eye[2] + t * d[2]
                foot = max(2 * t * tanx / W, 0.35 * dt)
                oc = min(max(np.log2(1 / max(det[1], 1.0) / foot) - 0.3, 1.5), 7.0)
                n = _gas(g, x, y, z, src, core, det, seed, oc)
                rx, ry, rz = x - src[0], y - src[1], z - src[2]
                r = np.sqrt(rx * rx + ry * ry + rz * rz) + 1e-9
                fa = (1 - rz / r) * 0.5 * na - 0.5
                fb = (np.arctan2(ry, rx) / (2 * np.pi)) % 1.0 * nb - 0.5
                a0, b0 = int(np.floor(fa)), int(np.floor(fb))
                wa, wb = fa - a0, fb - b0
                f = 0.0
                for q in range(4):
                    f += front[min(max(a0 + (q & 1), 0), na - 1), (b0 + (q >> 1)) % nb] * (wa if q & 1 else 1 - wa) * (wb if q >> 1 else 1 - wb)
                w = soft * f + 1e-6
                xi = 1 / (1 + np.exp(min(max((r - f) / w, -40.0), 40.0)))
                if r > 0.985 * f and f > 1.5:
                    xi = 1.0
                rim = xi * (1 - xi) * 4
                edge = min(1.0, 8 * min(x, 1 - x), 8 * min(y, 1 - y), 8 * min(z, 1 - z))
                fall = 1 / (1 + (r / neb_fall) ** 2) if neb_fall > 0 else 1.0
                for a in range(3):
                    em = (e_ion[a] * n * n * xi * fall + e_neu[a] * n * (1 - xi) + e_rim[a] * n * rim) * edge
                    ka = k_neu[a] * n * (1 - xi) * edge
                    q = np.exp(-ka * dt)
                    c[a] += T[a] * em * dt
                    T[a] *= q
            for a in range(3):
                img[py, px, a] = c[a]
                tr[py, px, a] = T[a]
    return img, tr


def nebula_rgb(T=2e4, oiii=0.0, heii=0.0, metals=0.0, shift=0.0, lya=0.0):
    """Colour of glowing gas per unit H-beta: Balmer lines, helium, oxygen, and
    the continuum of recombination and two-photon light (blue, and the reason a
    metal-free nebula is not simply pink)."""
    lam = np.linspace(0.08, 0.80, 7201)
    f = np.zeros_like(lam)
    t4 = T / 1e4
    for l, a in ((0.6563, 2.86 * t4**-0.05), (0.4861, 1.0), (0.4340, 0.47), (0.4102, 0.26), (0.5876, 0.12), (0.4471, 0.04),
                 (0.4686, heii), (0.5007, oiii), (0.4959, oiii / 2.98), (0.3727, metals), (0.3869, 0.08 * oiii), (0.1216, lya)):
        f += a * np.exp(-0.5 * ((lam - l) / 0.0006) ** 2) / (0.0006 * 2.5066)
    cont = 1 / (0.085 * t4**-0.55)                            # per micron, from W(Hb) ~ 850 A at 2x10^4 K
    f += cont * (lam / 0.486) ** -2.2 * (lam > 0.0912) * (1 + 0.9 * (lam < 0.3646))
    nu = f * lam**2 / 0.55**2
    lo = np.linspace(0.38, 0.75, 6000)                         # lines need a fine sum
    w = film.rgb_weights(lo)
    fl = np.interp(lo / (1 + shift), lam, f, left=0, right=0)
    white = 1 / lo**5 / np.expm1(14387.8 / (lo * film.WHITE_T))
    m = np.array([[1.75, -0.70, -0.05], [-0.22, 1.32, -0.10], [0.02, -0.17, 1.15]])
    return np.maximum(m @ ((w * fl).sum(1) / (w * white / np.interp(0.55, lo, white)).sum(1)), 0)
