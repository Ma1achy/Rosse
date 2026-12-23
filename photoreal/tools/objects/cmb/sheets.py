"""Maps to pictures: projections, colour scales, texture of polarisation."""
from __future__ import annotations
import os
import numpy as np
import scipy.fft as sf
from numba import njit, prange
from scipy.ndimage import map_coordinates
import background as bg
import boltzmann as bz
import sky
import sphere as sp

UK = bg.T0 * 1e6
C = lambda n: os.path.join(bz.CACHE, n)

# our own diverging scale, even steps in lightness: night blue - ivory - ember red
_ST = np.array([[0.02, 0.04, 0.20], [0.05, 0.20, 0.52], [0.18, 0.47, 0.76], [0.56, 0.77, 0.88], [0.97, 0.94, 0.86],
                [0.98, 0.74, 0.42], [0.91, 0.42, 0.15], [0.67, 0.13, 0.08], [0.30, 0.02, 0.05]])


def scale(v, lim):
    """False colour: value in -lim..lim to sRGB."""
    u = (np.clip(np.asarray(v) / lim, -1, 1) + 1) * 4
    i = np.minimum(u.astype(int), 7)
    f = (u - i)[..., None]
    f = f * f * (3 - 2 * f) * 0.35 + f * 0.65
    return _ST[i] * (1 - f) + _ST[i + 1] * f


def wide_scale(uk, lin=120.0, top=2.5e5):
    """False colour for skies with a galaxy: linear near zero, logarithmic above."""
    v = np.arcsinh(uk / lin) / np.arcsinh(top / lin)
    lo = scale(np.minimum(uk, 0), 450)
    u = np.clip(v, 0, 1)
    st = np.array([[0.97, 0.94, 0.86], [0.99, 0.78, 0.45], [0.90, 0.42, 0.14], [0.62, 0.12, 0.10], [0.45, 0.10, 0.25],
                   [0.62, 0.35, 0.60], [0.90, 0.82, 0.92], [1, 1, 1]])
    a = u * 7
    i = np.minimum(a.astype(int), 6)
    f = (a - i)[..., None]
    hi = st[i] * (1 - f) + st[i + 1] * f
    return np.where((uk < 0)[..., None], lo, hi)


def lookup(m, D, order=3):
    """Read a ring map at unit vectors (rings are near even in latitude)."""
    n, k = m.shape
    mu, _ = np.polynomial.legendre.leggauss(n)
    th = np.arccos(np.clip(D[..., 2], -1, 1))
    r = np.interp(th, np.arccos(mu)[::-1], np.arange(n)[::-1])
    p = np.mod(np.arctan2(D[..., 1], D[..., 0]) / (2 * np.pi) * k, k)
    # pad: wrap in longitude, continue over the poles
    q = 4
    a = np.concatenate([m[:, -q:], m, m[:, :q]], 1)
    s = np.roll(m, k // 2, 1)
    s = np.concatenate([s[:, -q:], s, s[:, :q]], 1)
    a = np.concatenate([s[:q][::-1], a, s[-q:][::-1]], 0)
    return map_coordinates(a, [r + q, p + q], order=order, mode="nearest")


def mollweide(w):
    """Unit vectors of an all-sky oval (h, w, 3), and the mask with soft edge."""
    h = w // 2
    x = ((np.arange(w) + 0.5) / w * 2 - 1) * 1.01
    y = -((np.arange(h) + 0.5) / h * 2 - 1) * 1.01
    X, Y = np.meshgrid(x, y)
    r2 = X * X + Y * Y
    t = np.arcsin(np.clip(Y, -1, 1))
    lat = np.arcsin(np.clip((2 * t + np.sin(2 * t)) / np.pi, -1, 1))
    lon = -np.pi * X / np.maximum(np.cos(t), 1e-6)
    lon = np.clip(lon, -np.pi, np.pi)
    D = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    return D, np.clip((1 - np.sqrt(r2)) * w / 2, 0, 1)


def patch_dirs(center, w, h, deg):
    """Gnomonic patch: unit vectors, and the pixel in radians."""
    import layer
    F = layer.frame_for(center)
    pix = np.radians(deg) / w
    x = (np.arange(w) - w / 2 + 0.5) * pix
    y = -(np.arange(h) - h / 2 + 0.5) * pix
    d = x[None, :, None] * F[0] + y[:, None, None] * F[1] + F[2]
    return d / np.linalg.norm(d, axis=-1, keepdims=True), pix


def polarise(psi, pix):
    """Q, U on a small patch from the potential (x right, y up; Q > 0 along x).

    Sixth-order local differences: nothing crosses the border but four cells of edge."""
    from scipy.ndimage import correlate1d
    d1 = np.array([-1, 9, -45, 0, 45, -9, 1]) / 60 / pix
    d2 = np.array([2, -27, 270, -490, 270, -27, 2]) / 180 / pix**2
    f = lambda a, k, ax: correlate1d(a, k, ax, mode="nearest")
    xx, yy = f(psi, d2, 1), f(psi, d2, 0)
    xy = -f(f(psi, d1, 1), d1, 0)               # rows run down
    # minus: a wave with a positive source is polarised along its own direction
    return yy - xx, -2 * xy


@njit(parallel=True, fastmath=True)
def lic(noise, ang, L):
    """Texture smeared along headless directions (line integral convolution)."""
    h, w = noise.shape
    out = np.zeros((h, w))
    for j in prange(h):
        for i in range(w):
            t = n = 0.0
            for s in (-1.0, 1.0):
                x, y = float(i), float(j)
                px, py = s * np.cos(ang[j, i]), -s * np.sin(ang[j, i])
                for q in range(L):
                    a, b = int(x + 0.5), int(y + 0.5)
                    if a < 0 or b < 0 or a >= w or b >= h:
                        break
                    g = 1 - q / L
                    t += g * noise[b, a]
                    n += g
                    dx, dy = np.cos(ang[b, a]), -np.sin(ang[b, a])
                    if dx * px + dy * py < 0:
                        dx, dy = -dx, -dy
                    x += dx
                    y += dy
                    px, py = dx, dy
            out[j, i] = t / max(n, 1e-9)
    return out


def full_temperature(nlat=1536, top=5, lmax=1535, lensed=True):
    """dT in uK: shared field to band `top`, random above it, bent by matter in front."""
    p = C(f"sky_{top}_{nlat}.npy")
    if os.path.exists(p):
        return np.load(p)
    g = sp.Grid(nlat)
    m = np.load(C(f"full_T_{top}_{nlat}.npy")).astype(float)
    t, _ = sky.random_rest(top, lmax, sky.SEED)
    m = m + sp.synthesise(t, g)
    if lensed:
        f = np.load(C("full_L_3_384.npy")).astype(float)
        al = sp.analyse(f, sp.Grid(384), 260)
        phi = sp.synthesise(al, g)
        th = np.arccos(g.mu)
        dt = np.gradient(phi, th, axis=0)
        dp = np.gradient(np.concatenate([phi[:, -1:], phi, phi[:, :1]], 1), 2 * np.pi / g.nlon, axis=1)[:, 1:-1]
        s = np.sin(th)[:, None]
        dp = dp / s
        D = g.directions()
        et = np.stack([g.mu[:, None] * np.cos(g.phi), g.mu[:, None] * np.sin(g.phi), np.broadcast_to(-s, phi.shape)], -1)
        ep = np.stack([np.broadcast_to(-np.sin(g.phi), phi.shape), np.broadcast_to(np.cos(g.phi), phi.shape), np.zeros(phi.shape)], -1)
        D = D + dt[..., None] * et + dp[..., None] * ep
        print("lens rms arcmin", np.degrees(np.sqrt((dt**2 + dp**2).mean())) * 60)
        m = lookup(m, D / np.linalg.norm(D, axis=-1, keepdims=True))
    m = (m * UK).astype(np.float32)
    np.save(p, m)
    return m


def smooth(m, fwhm_arcmin, lmax=1500):
    g = sp.Grid(len(m))
    a = sp.analyse(m.astype(float), g, lmax)
    l = np.arange(lmax + 1)
    s = np.radians(fwhm_arcmin / 60) / 2.35482
    return sp.synthesise(a * np.exp(-0.5 * l * (l + 1) * s * s)[:, None], g)


def foreground_maps(nlat=1024):
    p = C(f"fg_{nlat}.npz")
    if os.path.exists(p):
        return dict(np.load(p))
    import foreground as fg
    D = sp.Grid(nlat).directions()
    # galactic frame: the plane is z = 0 and longitude 0 looks at the centre
    d = (D * np.array([-1, -1, 1.0])).reshape(-1, 3)
    c = fg.columns(d, np.pi / nlat)
    c = {k: v.reshape(nlat, -1).astype(np.float32) for k, v in c.items()}
    np.savez(p, **c)
    return c


if __name__ == "__main__":
    import time
    t = time.time()
    foreground_maps()
    print("foreground", time.time() - t)
