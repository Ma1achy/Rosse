"""Test pictures that no branch had: black space, stars, galaxies, smooth skies, snow. Drawn from numbers, fixed seeds."""
import sys, numpy as np
from PIL import Image

W, H = 3024, 1890

def field(rng, beta, w=W, h=H):
    """Smooth random field with power k^-beta, mean 0, standard deviation 1."""
    k = np.hypot(np.fft.fftfreq(h)[:, None] * h, np.fft.rfftfreq(w)[None] * w); k[0, 0] = 1
    f = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h, w))) * k ** (-beta / 2), (h, w))
    return ((f - f.mean()) / f.std()).astype(np.float32)

def stars(rng, img, n, faint=.004, slope=1.1, tint=.25):
    flux = faint * rng.random(n) ** (-1 / slope)
    x, y, s = rng.random(n) * W, rng.random(n) * H, .8
    warm = rng.normal(0, tint, n)
    col = np.stack([1 + warm, np.ones(n), 1 - warm], 1).clip(.2, 2)
    for r in range(-6, 7):
        for c in range(-6, 7):
            px, py = np.floor(x).astype(int) + c, np.floor(y).astype(int) + r
            ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
            d2 = (px + .5 - x) ** 2 + (py + .5 - y) ** 2
            p = np.exp(-d2 / (2 * s * s)) + .004 / (1 + d2)
            np.add.at(img, (py[ok], px[ok]), (flux * p)[ok, None] * col[ok])

def srgb(x, rng=None):
    x = np.clip(x, 0, 1); y = np.where(x <= .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055) * 255
    return np.clip(np.floor(y + (rng.random(y.shape) if rng is not None else .5)), 0, 255).astype(np.uint8)

Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X = (X - W / 2) / H; Y = (Y - H / 2) / H

def galaxy(rng, tilt, turn, size, arms=2, wind=3.6, bright=1.):
    c, s = np.cos(turn), np.sin(turn); u = X * c + Y * s; v = (-X * s + Y * c) / tilt
    r = np.hypot(u, v) / size + 1e-3; a = np.arctan2(v, u)
    n, m = field(rng, 2.6), field(rng, 2.2)
    arm = np.exp(2.2 * np.cos(arms * (a - wind * np.log(r + .08)) + .6 * n) - 2.2)
    disc = np.exp(-r * 3.2) * (.35 + 1.5 * arm * np.exp(.5 * m)); dust = np.exp(-1.6 * np.exp(-r * 2) * np.clip(arm * 1.1 + .45 * m, 0, 3))
    bulge = np.exp(-(r / .09) ** .8) * 2.2
    blue = arm * np.exp(-r * 2.4)
    img = np.stack([disc * .95 + bulge * 1.1, disc * .9 + bulge * .9, disc * (.8 + .5 * blue) + bulge * .62], 2) * dust[..., None] ** np.array([.7, 1, 1.35])
    knots = np.clip(field(rng, 1.2) - 2.3, 0, 2) * blue
    img += knots[..., None] * np.array([1.1, .45, .8])
    return img.astype(np.float64) * bright

def made():
    R = np.random.default_rng
    yield 'black', np.zeros((H, W, 3), np.uint8)
    r = R(1); i = np.zeros((H, W, 3)); stars(r, i, 900); yield 'space-few-stars', srgb(i)
    r = R(2); i = np.zeros((H, W, 3)); stars(r, i, 60000, .006); yield 'space-many-stars', srgb(i)
    r = R(3); i = galaxy(r, .9, .4, 1.1); stars(r, i, 2500); yield 'galaxy-face', srgb(i)
    r = R(4); i = galaxy(r, .22, .5, 1.2, 2, 3, 1.3); stars(r, i, 1500); yield 'galaxy-tilted', srgb(i)
    r = R(5); i = galaxy(r, .6, -.7, .28); stars(r, i, 700); yield 'galaxy-small', srgb(i)
    r = R(6); n = field(r, 3.1); i = (np.exp(.9 * n) * .05)[..., None] * np.array([1.4, .5, .6]) + (np.exp(.8 * field(r, 3.4)) * .02)[..., None] * np.array([.2, .7, 1.1]); i = i.astype(np.float64); stars(r, i, 6000); yield 'nebula', srgb(i)
    t = (Y + .5)[..., None]; yield 'sky-clear', srgb(np.array([.09, .22, .62]) * (1 - t) + np.array([.5, .66, .86]) * t)
    r = R(8); yield 'sky-clear-dithered', srgb(np.array([.03, .09, .33]) * (1 - t) + np.array([.42, .5, .66]) * t, r)
    yield 'sky-sunset', srgb((np.array([.05, .06, .2]) * (1 - t) + np.array([.95, .42, .14]) * t ** 2.2))
    r = R(10); n = field(r, 2.8); m = field(r, 1.6); yield 'snow', srgb((.80 + .05 * n + .012 * m)[..., None] * np.array([.94, .97, 1.02]), r)
    yield 'white-out', srgb(np.ones((H, W, 3)) * (.93 + .05 * X[..., None]))
    yield 'grey-flat', np.full((H, W, 3), 128, np.uint8)
    r = R(13); d = np.hypot(X + .3, Y - .9); n = field(r, 2.6)
    ball = np.clip(1 - d / 1.05, 0, 1) ** .35 * (.25 + .06 * n); air = np.exp(-np.clip(d - 1.05, 0, 9) * 28) * (d > 1.05)
    i = ball[..., None] * np.array([.5, .62, .9]) + air[..., None] * np.array([.1, .3, .8]); i = i.astype(np.float64); stars(r, i, 500); yield 'limb', srgb(i)
    r = R(14); n = field(r, 2.4); yield 'clouds', srgb(np.clip(.45 + .2 * n, 0.02, .97)[..., None] * np.array([.96, .98, 1.0]))
    r = R(15); n = field(r, 1.8); yield 'dunes', srgb(np.clip(.32 + .05 * np.sin(38 * (Y + .05 * field(r, 4)) + 6 * X) + .03 * n, 0, 1)[..., None] * np.array([1.2, .8, .5]))

if __name__ == '__main__':
    for name, img in made(): Image.fromarray(img).save(f'{sys.argv[1]}/m-{name}.png', compress_level=1)
