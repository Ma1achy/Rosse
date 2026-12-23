"""Many lenses in one sheet: a quasar or supernova behind the stars of a lens galaxy, a star behind a cluster.
Lengths in the source plane in units of the Einstein radius of one solar mass (or the mean mass, as given)."""
import numpy as np
from numba import njit, prange

P = dict(cache=True, parallel=True, fastmath={'contract', 'arcp', 'reassoc', 'nsz'}, error_model='numpy')


@njit(**P)
def _bend(X, Y, sx, sy, m):
    ax = np.empty(X.shape); ay = np.empty(X.shape)
    for i in prange(X.size):
        a = 0.; b = 0.
        for k in range(len(m)): dx = X.flat[i] - sx[k]; dy = Y.flat[i] - sy[k]; w = m[k] / (dx * dx + dy * dy + 1e-18); a += w * dx; b += w * dy
        ax.flat[i] = a; ay.flat[i] = b
    return ax, ay


@njit(cache=True, error_model='numpy')
def _lists(sx, sy, m, x0, y0, hx, hy, nx, ny, near, cell):
    """For each image-plane cell, the stars close enough to need exact treatment inside it."""
    head = np.zeros(nx * ny + 1, np.int64)
    for turn in range(2):
        if turn == 1:
            for c in range(nx * ny): head[c + 1] += head[c]
            lst = np.zeros(head[-1], np.int32); at = head.copy()
        for k in range(len(m)):
            i = int(np.floor((sx[k] - x0) / hx)); j = int(np.floor((sy[k] - y0) / hy)); e = near + int(np.sqrt(m[k]) * .5 / cell)
            for q in range(max(j - e, 0), min(j + e + 1, ny)):
                for p in range(max(i - e, 0), min(i + e + 1, nx)):
                    if turn == 0: head[q * nx + p + 1] += 1
                    else: lst[at[q * nx + p]] = k; at[q * nx + p] += 1
    return head, lst


@njit(**P)
def _deposit(bx, by, K, half, n, x0, y0, hx, hy, sx, sy, m, head, lst, parts=8):
    """Each image-plane cell is cut in K x K. Far stars and the sheet are interpolated from the four corners, near stars are
    summed exactly. The share of cell area landing in a map pixel is the magnification there."""
    s = n / (2 * half); w = hx * hy / (K * K) * s * s; ny, nx = bx.shape[0] - 1, bx.shape[1] - 1; O = np.zeros((parts, n, n)); D = np.zeros(parts, np.int64)
    for t in prange(parts):
        cx = np.empty(4); cy = np.empty(4)
        for j in range(ny * t // parts, ny * (t + 1) // parts):
            for i in range(nx):
                c = j * nx + i; h0, h1 = head[c], head[c + 1]; D[t] += h1 - h0
                for q in range(4):
                    J, I = j + q // 2, i + q % 2; cx[q] = bx[J, I]; cy[q] = by[J, I]
                    for g in range(h0, h1): k = lst[g]; dx = x0 + I * hx - sx[k]; dy = y0 + J * hy - sy[k]; f = m[k] / (dx * dx + dy * dy + 1e-18); cx[q] += f * dx; cy[q] += f * dy
                for b in range(K):
                    v = (b + .5) / K; Y = y0 + (j + v) * hy
                    for a in range(K):
                        u = (a + .5) / K; X = x0 + (i + u) * hx
                        p = (1 - v) * ((1 - u) * cx[0] + u * cx[1]) + v * ((1 - u) * cx[2] + u * cx[3]); q_ = (1 - v) * ((1 - u) * cy[0] + u * cy[1]) + v * ((1 - u) * cy[2] + u * cy[3])
                        for g in range(h0, h1): k = lst[g]; dx = X - sx[k]; dy = Y - sy[k]; f = m[k] / (dx * dx + dy * dy + 1e-18); p -= f * dx; q_ -= f * dy
                        I = int(np.floor((p + half) * s)); J = int(np.floor((q_ + half) * s))
                        if 0 <= I < n and 0 <= J < n: O[t, J, I] += w
    out = np.zeros((n, n))
    for t in range(parts): out += O[t]
    return out, D.sum() * K * K


def magnification_map(kappa, gamma, kstar, half, n, mass=.3, spread=0., seed=1, cell=.12, K=12, margin=8., near=3., aspect=1.):
    """Map of 2 half x 2 half, n x n pixels. kstar of kappa is in stars (mean mass `mass`, log-normal spread), the rest smooth.
    Stars fill a disc; the smooth sheet removes that disc's mean, so far stars pull as a sheet would. APPROXIMATE edges.
    Returns (map, stars, counts)."""
    kx, ky = 1 - kappa - gamma, 1 - kappa + gamma; wx = half / abs(kx) + margin; wy = half * aspect / abs(ky) + margin
    R = np.hypot(wx, wy) * 1.15; rng = np.random.default_rng(seed); N = max(int(rng.poisson(kstar * R * R / mass)), 1)
    r = R * np.sqrt(rng.random(N)); f = 2 * np.pi * rng.random(N); sx, sy = r * np.cos(f), r * np.sin(f); m = mass * np.exp(spread * rng.normal(size=N) - spread**2 / 2)
    nx, ny = int(np.ceil(2 * wx / cell)), int(np.ceil(2 * wy / cell)); x = np.linspace(-wx, wx, nx + 1); y = np.linspace(-wy, wy, ny + 1); X, Y = np.meshgrid(x, y)
    # mean field of the star disc is kstar * position: give it back, so that the total convergence is kappa
    ks = m.sum() / R**2; cx, cy = kx + ks, ky + ks; ax, ay = _bend(X, Y, sx, sy, m); bx, by = cx * X - ax, cy * Y - ay
    hx, hy = x[1] - x[0], y[1] - y[0]; head, lst = _lists(sx, sy, m, -wx, -wy, hx, hy, nx, ny, int(near), cell)
    out, d = _deposit(bx, by, K, half, n, -wx, -wy, hx, hy, sx, sy, m, head, lst)
    return out, np.stack([sx, sy, m]), dict(stars=N, corners=bx.size, rays=nx * ny * K * K, near_terms=int(d), corner_terms=bx.size * N, per_pixel=nx * ny * K * K / n / n / abs(1 / (kx * ky)))


def smooth(mp, r_px, profile='disc'):
    """Map for a source of half-light radius r_px pixels (periodic edges)."""
    n = mp.shape[0]; k = np.fft.fftfreq(n) * n; q = np.hypot(*np.meshgrid(k, k)) / max(r_px, 1e-9)
    if profile == 'disc': s = (q < np.sqrt(2)) * 1.
    elif profile == 'gauss': s = np.exp(-q * q * np.log(2))
    else:                                                        # thin disc, T ~ r^-3/4, one wavelength: half light at 2.44 r_lambda
        x = np.maximum(q * 2.44, 1e-3); s = 1 / np.expm1(np.minimum(x**.75, 500))
    s[0, 0] = max(s[0, 0], 1e-300) if r_px > .3 else 1e30
    return np.fft.irfft2(np.fft.rfft2(mp) * np.fft.rfft2(s / s.sum()), s=mp.shape)


def along(mp, x, y):
    """Values at pixel positions, bilinear."""
    from scipy.ndimage import map_coordinates
    return map_coordinates(mp, [y, x], order=1, mode='wrap')


def scale_quasar(zl, zs, m=1., H0=70., Om=.3):
    """Einstein radius of mass m: (theta_E in micro-arcsec, R_E at the lens in AU, R_E at the source in AU)."""
    z = np.linspace(0, zs, 4001); e = 1 / np.sqrt(Om * (1 + z)**3 + 1 - Om); c = np.concatenate([[0], np.cumsum((e[1:] + e[:-1]) / 2 * np.diff(z))]) * C_ / H0
    chi = lambda q: np.interp(q, z, c); Dl, Ds = chi(zl) / (1 + zl), chi(zs) / (1 + zs); Dls = (chi(zs) - chi(zl)) / (1 + zs)
    from units import RG, PC_AU
    k = PC_AU * 1e6; th = np.sqrt(4 * RG * m * Dls / (Dl * Ds) / k); return th * PC_AU * 1e6, th * Dl * k, th * Ds * k


C_ = 299792.458
