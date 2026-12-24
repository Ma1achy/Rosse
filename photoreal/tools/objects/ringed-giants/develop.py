"""Light to picture: true stars behind, telescope glare, exposure, film. Uses glare() and film() of planet-giants/light.py."""
import numpy as np
from scipy.fft import rfft2
from globe import screen
from light import glare, film, save, LUM
SUNLUX = 133000.
def star_table(seed=21, faint=10.5):
    """The whole sky once: direction, magnitude, colour. Counts log N(<m) = 0.51 m + 0.72 over the sphere to mag 6, flattening after (PRIOR: 9,100 to 6.5, about 340,000 to 10.5); crowded toward a galactic plane."""
    g = np.random.default_rng(seed); m = np.linspace(-1.5, faint, 400); N = 10**(.51 * m + .72 - .009 * np.maximum(m - 5, 0)**2); n = int(N[-1]); mag = np.interp(np.sort(g.random(n)) * N[-1], N, m)
    b = np.where(g.random(n) < .55, np.arcsin(g.uniform(-1, 1, n)), np.clip(g.laplace(0, .16, n), -1.5, 1.5)); l = g.uniform(0, 2 * np.pi, n); D = np.stack([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)], 1)
    a, c = np.radians(60.), np.radians(35.); Q = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]) @ np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    T = np.where(g.random(n) < .42, g.lognormal(np.log(4500), .14, n), g.lognormal(np.log(8200), .28, n)); e = np.array([.61, .55, .46]); bb = lambda T: 1 / (np.exp(14388 / (e * T)) - 1) / e**5; c = bb(T[:, None]) / bb(5772.); c /= (c @ LUM)[:, None]; return D @ Q.T, mag, c
_S = None
def stars(v, sigma=.62):
    """Background stars for a camera, cd/m2 on screen axes: each a small round image holding its true light."""
    global _S
    if _S is None: _S = star_table()
    D, m, c = _S; F, R, U = v.frame(); t = np.tan(np.radians(v.fov) / 2); z = D @ F; k = z > .05; x, y = (D[k] @ R) / z[k] / t, (D[k] @ U) / z[k] / t; X = (x + 1) / 2 * v.w - .5; Y = v.h / 2 - y * v.w / 2 - .5; q = (X > 4) & (X < v.w - 5) & (Y > 4) & (Y < v.h - 5); X, Y, m, c = X[q], Y[q], m[k][q], c[k][q]; out = np.zeros((v.h, v.w, 3))
    px = (2 * t / v.w)**2; f = 2.54e-6 * 10**(-.4 * m) / px; i, j = np.round(Y).astype(int), np.round(X).astype(int); W = 0; G = {}
    for a in range(-3, 4):
        for b in range(-3, 4): G[a, b] = np.exp(-((i + a - Y)**2 + (j + b - X)**2) / (2 * sigma**2)); W = W + G[a, b]
    for (a, b), g in G.items(): np.add.at(out, (i + a, j + b), c * (f * g / W)[:, None])
    return out
def star_disc(v, sun, theta):
    """The planet's own star as a true disc in the frame, against a white surface facing it (1 / theta^2 brighter). Shown through the same lens as all else."""
    F, R, U = v.frame(); t = np.tan(np.radians(v.fov) / 2); z = sun @ F
    if z < .05: return np.zeros((v.h, v.w, 1))
    x, y = np.meshgrid(((np.arange(v.w) + .5) / v.w * 2 - 1) * t, (v.h / 2 - np.arange(v.h) - .5) * 2 / v.w * t); d = np.hypot(x - (sun @ R) / z, y - (sun @ U) / z); px = 2 * t / v.w; r = max(theta, .8 * px); return (np.clip((r - d) / px + .5, 0, 1) * (theta / r)**2 / theta**2)[..., None]
def picture(img, cov, v, au, ev=.55, scatter=.012, sky=True, extra=None, sat=1., knee=.45):
    """img in units of a white surface facing the star. ev: how bright that white surface is exposed before the shoulder."""
    L = screen(img) * SUNLUX / au**2 / np.pi
    if extra is not None: L = L + extra
    if sky: L = L + stars(v) * cov[..., None]
    return film(glare(L, scatter=scatter), ev / (SUNLUX / au**2 / np.pi), knee=knee, sat=sat), L
