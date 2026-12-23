"""Sky behind, glare, exposure, film, labels. Glare and film: ../planet-discs-2/develop.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from numba import njit, prange
from light import *
import develop as V
from sheets import label, tile, font


@njit(cache=True, parallel=True, fastmath=True)
def _cloud(f, r, u, t, w, h, sd, sc):
    a = np.zeros((h, w, 2), np.float32)
    for j in prange(h):
        for i in range(w):
            p = f + (i + .5 - w / 2) / w * 2 * t * r - (j + .5 - h / 2) / w * 2 * t * u; p = p / math.sqrt((p * p).sum()) * sc
            q = fbm(p[0] + 7, p[1], p[2], 0, 4, sd + 3); a[j, i, 0] = fbm(p[0] + .5 * q, p[1] - .4 * q, p[2] + .3 * q, 0, 9, sd); a[j, i, 1] = fbm(p[0] * 1.7 + .3 * q, p[1] * 1.7, p[2] * 1.7 + 4, 0, 8, sd + 40)
    return a


def sky(cam, um, seed=5, dark=2.2, glow=1.0, scale=None, stars=1.0, limit=19.0):
    """What lies behind: field stars with real counts and colours, dimmed and reddened by the parent cloud, and the cloud's own faint light
    (starlight scattered by dust, a little hydrogen). `scale`: cloud cells per radian; default a few across the frame."""
    rng = np.random.default_rng(seed); sc = scale or 1.6 / cam.t; N = _cloud(cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, seed, sc); tau = dark * np.exp(1.9 * N[..., 0]); m = int(5e-3 * cam.w * cam.h * stars)
    V_ = limit + np.log10(rng.uniform(1e-6, 1, m)) / 0.36; T = np.clip(10**rng.normal(3.70, 0.12, m), 2700, 22000); x, y = rng.uniform(1, cam.w - 2, m), rng.uniform(1, cam.h - 2, m); f = 6.8e-5 * 10**(-0.4 * (V_ + 26.74)); nu = [C * 1e6 / u for u in um]
    B = lambda k, t: 1 / np.expm1(np.minimum(HK * k / t, 80)); col = np.stack([B(k, T) / B(k, 5772.) for k in nu], -1) / (B(C * 1e6 / .55, T) / B(C * 1e6 / .55, 5772.))[:, None]
    e = np.array([(0.55 / u)**1.4 for u in um]); i, j = x.astype(int), y.astype(int); f = f[:, None] * col * np.exp(-tau[j, i, None] * e) / cam.pix**2
    out = np.zeros((cam.h, cam.w, 3)); splat(out, x, y, f); g = 1 - np.exp(-tau); c = np.array([1.0, .72, .55]) if um[0] < 1 else np.array([1., .9, .8]); out += glow * 3e-14 * (g * np.exp(-.35 * tau) * np.exp(1.2 * N[..., 1]))[..., None] * c; return out


def field(n=260000, seed=9, limit=19.0):
    """Stars fixed on the whole sky, for a moving camera: directions, light and colour temperature."""
    g = np.random.default_rng(seed); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; m = limit + np.log10(g.uniform(1e-6, 1, n)) / 0.36; return d, 6.8e-5 * 10**(-0.4 * (m + 26.74)), np.clip(10**g.normal(3.70, 0.12, n), 2700, 22000)


def sky_fixed(cam, um, F, seed=5, dark=2.2, glow=1.0, scale=3.0, boost=1.0):
    """As sky(), with everything fixed in direction, so that a moving eye sees it stand still."""
    d, f, T = F; z = d @ cam.f; ok = z > 0.2; d, f, T, z = d[ok], f[ok], T[ok], z[ok]; x, y = cam.w / 2 + d @ cam.r / z / cam.pix, cam.h / 2 - d @ cam.u / z / cam.pix; ok = (x > 1) & (x < cam.w - 2) & (y > 1) & (y < cam.h - 2); x, y, f, T = x[ok], y[ok], f[ok], T[ok]
    N = _cloud(cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, seed, scale); tau = dark * np.exp(1.9 * N[..., 0]); nu = [C * 1e6 / u for u in um]; B = lambda k, t: 1 / np.expm1(np.minimum(HK * k / t, 80)); col = np.stack([B(k, T) / B(k, 5772.) for k in nu], -1) / (B(C * 1e6 / .55, T) / B(C * 1e6 / .55, 5772.))[:, None]
    e = np.array([(0.55 / u)**1.4 for u in um]); out = splat(np.zeros((cam.h, cam.w, 3)), x, y, boost * f[:, None] * col * np.exp(-tau[y.astype(int), x.astype(int), None] * e) / cam.pix**2); g = 1 - np.exp(-tau); return out + glow * 3e-14 * (g * np.exp(-.35 * tau) * np.exp(1.2 * N[..., 1]))[..., None] * np.array([1.0, .72, .55])


def splat(out, x, y, f):
    i, j = np.floor(x - .5).astype(int), np.floor(y - .5).astype(int); a, b = x - .5 - i, y - .5 - j
    for di, wa in ((0, 1 - a), (1, a)):
        for dj, wb in ((0, 1 - b), (1, b)): ok = (i + di >= 0) & (i + di < out.shape[1]) & (j + dj >= 0) & (j + dj < out.shape[0]); np.add.at(out, (j[ok] + dj, i[ok] + di), (f * (wa * wb)[:, None])[ok])
    return out


def finish(name, img, s, cam, mid=None, pct=80, local=0.55, share=0.05, sat=1.25, wb=(0.92, 1.0, 1.12), occult=0.02, gain=1.0, text='', sub='', dist=None, latitude=0.95, save=True):
    """Glare from the true brightness, exposure, film. `occult`: the direct star dimmed as by an occulting disc (written on the picture)."""
    a = img.copy()
    for i, (x, y, f) in enumerate(s.points):
        if -50 < x < cam.w + 50 and -50 < y < cam.h + 50: splat(a, np.array([x]), np.array([y]), (f * (occult if i == 0 else 1))[None])
    if save: os.makedirs('out/linear', exist_ok=True); np.savez_compressed(f'out/linear/{name}.npz', img=(a / max(a.max(), 1e-30)).astype('f4'), scale=a.max())
    if isinstance(wb, str): v = np.maximum(a.reshape(-1, 3), 0); q = np.percentile(v, 90, axis=0); wb = q[1] / np.maximum(q, 1e-30)
    b = V.glare(a * np.array(wb), share=share); m = mid or np.percentile(V.lum(b), pct); s.mid = m; p = V.film(b, m / gain, local=local, sat=sat, latitude=latitude, radius=0.04)
    im = Image.fromarray((p * 255 + 0.5 * np.random.default_rng(1).random(p.shape)).clip(0, 255).astype('u1')); label(im, text, sub, cam, dist)
    if save: os.makedirs('out', exist_ok=True); im.save(f'out/{name}.png'); print('wrote', name, flush=True)
    return im
