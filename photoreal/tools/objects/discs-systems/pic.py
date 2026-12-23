"""From linear light to a picture. Everything before `develop` is linear; glare, exposure and tone curve are applied here, in that order.
Unit of light: the surface brightness of a 5772 K black body in each band, so sunlight on a white wall is neutral."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
from core import *
from transfer import planck

VIS, NIR = (0.62, 0.545, 0.45), (2.2, 1.65, 1.25)
FONT = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data/fonts/ttf/DejaVuSans.ttf')


def white(um): return np.array([planck(C * 1e6 / u, 5772.0) for u in um])


def sky(cam, um, seed=3, limit=10.5, density=1.0, seen=None):
    """A made-up star field with real counts (N doubles about every 0.6 mag) and real colours. Added as light per pixel; `seen` dims it."""
    rng = np.random.default_rng(seed); h, w = cam.h, cam.w; area = (cam.scale * w) * (cam.scale * h)
    n = int(9000 * 10**(0.5 * (limit - 6.5)) / (4 * math.pi) * area * density)
    n = min(n, 40000); V = limit + 2 * np.log10(rng.uniform(1e-7, 1, n)); T = np.clip(10**rng.normal(3.76, 0.13, n), 2800, 25000)
    x, y = rng.uniform(1, w - 2, n), rng.uniform(1, h - 2, n); ref = white(um); out = np.zeros((h, w, len(um)))
    flux = 6.8e-5 * 10**(-0.4 * (V + 26.74)) / cam.scale**2
    c = np.array([[planck(C * 1e6 / u, t) for u in um] for t in T]) / ref; c /= np.array([planck(C * 1e6 / 0.55, t) for t in T])[:, None] / planck(C * 1e6 / 0.55, 5772.0)
    _splat(out, x, y, c * flux[:, None]); return out if seen is None else out * seen


def _splat(out, x, y, val):
    i, j = np.floor(x - 0.5).astype(int), np.floor(y - 0.5).astype(int); a, b = x - 0.5 - i, y - 0.5 - j
    for di, wa in ((0, 1 - a), (1, a)):
        for dj, wb in ((0, 1 - b), (1, b)):
            ii, jj = i + di, j + dj; ok = (ii >= 0) & (ii < out.shape[1]) & (jj >= 0) & (jj < out.shape[0])
            np.add.at(out, (jj[ok], ii[ok]), val[ok] * (wa * wb)[ok, None])


def add_star(img, cam, scene, um, cover=1.0):
    """The star itself: its true light through the disc, in the pixel it falls on. cover < 1 is an occulting mask."""
    T, omega = scene.star_seen(cam); x, y, z = cam.project((0, 0, 0))
    if z > 0: _splat(img, np.array([x]), np.array([y]), (np.array([planck(C * 1e6 / u, scene.teff) for u in um]) / white(um) * T * omega * cover)[None])
    return img


def glare(img, core=0.75, share=0.03, knee=2.0):
    """Telescope blur: a tight core (sigma in pixels) and faint wings falling as angle^-3, `share` of the light. Light conserved."""
    h, w = img.shape[:2]; H, W = 2 * h, 2 * w
    y, x = np.meshgrid(np.fft.fftfreq(H, 1 / H), np.fft.fftfreq(W, 1 / W), indexing='ij'); r2 = x * x + y * y
    k = np.exp(-r2 / (2 * core**2)); k *= (1 - share) / k.sum(); q = (1 + r2 / knee**2)**-1.5; k += share * q / q.sum()
    K = np.fft.rfft2(k)
    return np.stack([np.fft.irfft2(np.fft.rfft2(img[..., c], (H, W)) * K, (H, W))[:h, :w] for c in range(img.shape[2])], -1)


def develop(img, mid, depth=40.0, gamma=1.25):
    """Exposure and film curve. Light `mid` lands at 0.22 of full scale; `depth` times it is white (asinh shoulder). gamma > 1
    deepens the shadows, as print film does."""
    img = np.maximum(img, 0); lum = np.abs(img @ np.array([0.2126, 0.7152, 0.0722])) + 1e-300; x = lum / mid
    y = (np.arcsinh(x * 1.2) / np.arcsinh(depth * 1.2))**gamma; y = np.where(y > 0.75, 0.75 + 0.25 * np.tanh((y - 0.75) / 0.25), y)
    rgb = img / lum[..., None] * y[..., None]; over = np.maximum(rgb.max(-1) - 1, 0)[..., None]
    rgb = np.clip(rgb + over / (0.4 + over) * (y[..., None] - rgb), 0, 1)              # bright colours go pale, as on film
    return np.where(rgb < 0.0031308, 12.92 * rgb, 1.055 * np.maximum(rgb, 1e-9)**(1 / 2.4) - 0.055)


def heat(t, lo, hi, power=0.6, cmap='inferno'):
    return matplotlib.colormaps[cmap](np.clip((np.maximum(t, 0) - lo) / (hi - lo), 0, 1)**power)[..., :3]


def beam(a, sigma):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, (sigma, sigma) + (0,) * (a.ndim - 2))


def label(rgb, text, sub='', bar=None, size=None):
    """rgb float [0, 1]. bar = (pixels, text)."""
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)); d = ImageDraw.Draw(im); w, h = im.size; s = size or max(w // 48, 14)
    f, g = ImageFont.truetype(FONT, s), ImageFont.truetype(FONT, int(s * 0.72)); p = s // 2
    d.text((p, p), text, (240, 240, 240), f, stroke_width=1, stroke_fill=(0, 0, 0)); d.text((p, p + int(s * 1.3)), sub, (190, 190, 190), g, stroke_width=1, stroke_fill=(0, 0, 0))
    if bar:
        x1, y = w - p, h - p - s // 3; d.line((x1 - bar[0], y, x1, y), (230, 230, 230), max(2, s // 8)); d.text((x1 - bar[0], y - int(s * 1.1)), bar[1], (230, 230, 230), g, stroke_width=1, stroke_fill=(0, 0, 0))
    return im


def grid(ims, cols, gap=8):
    w, h = ims[0].size; n = (len(ims) + cols - 1) // cols; out = Image.new('RGB', (cols * w + (cols - 1) * gap, n * h + (n - 1) * gap), (24, 24, 24))
    for k, im in enumerate(ims): out.paste(im, ((k % cols) * (w + gap), (k // cols) * (h + gap)))
    return out


def save(im, name, quality=92):
    os.makedirs('out', exist_ok=True); p = os.path.join('out', name); im.convert('RGB').save(p, quality=quality); print('wrote', p, im.size)
