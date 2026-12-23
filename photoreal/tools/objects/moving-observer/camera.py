"""Projection, eye glare, film and files. Light is linear cd/m2 (XYZ) until `develop`."""
import math, os
import numpy as np
from numba import njit, prange
import spectra as S
from observer import unit


class Camera:
    """kind: 'flat' ordinary lens; 'dome' equal steps of angle from the axis; 'sky' whole sky, equal-area ellipse."""
    def __init__(self, forward, up=(0, 0, 1), fov=60., w=1920, h=1080, kind='flat'):
        self.f = unit(forward); r = np.cross(self.f, up); self.r = unit(r); self.u = np.cross(self.r, self.f); self.w, self.h, self.kind = w, h, kind; f = math.radians(fov)
        self.pix = 2 * math.tan(f / 2) / w if kind == 'flat' else f / w if kind == 'dome' else 4 * math.sqrt(2) / (w * .97)

    def rays(self, x, y):
        """Unit directions for pixel positions (pixel centres at +.5), and which are inside the picture."""
        X, Y = (np.asarray(x, float) - self.w / 2) * self.pix, (self.h / 2 - np.asarray(y, float)) * self.pix; ok = np.ones(np.broadcast(X, Y).shape, bool)
        if self.kind == 'flat': a, b, c = X, Y, 1 + 0 * X * Y
        elif self.kind == 'dome': t = np.hypot(X, Y); s = np.sinc(t / np.pi); a, b, c = X * s, Y * s, np.cos(t); ok = t < np.pi
        else:
            q = Y / math.sqrt(2); ok = (X / (2 * math.sqrt(2)))**2 + q**2 < 1; q = np.clip(q, -1, 1); th = np.arcsin(q); lat = np.arcsin(np.clip((2 * th + np.sin(2 * th)) / np.pi, -1, 1)); lon = np.pi * X / (2 * math.sqrt(2) * np.maximum(np.cos(th), 1e-6)); lon = np.clip(lon, -np.pi, np.pi)
            a, b, c = np.cos(lat) * np.sin(lon), np.sin(lat) + 0 * lon, np.cos(lat) * np.cos(lon)
        return unit(a[..., None] * self.r + b[..., None] * self.u + c[..., None] * self.f), ok

    def grid(self, ss=1, off=(.5, .5)):
        x = (np.arange(self.w * ss) + off[0]) / ss; y = (np.arange(self.h * ss) + off[1]) / ss; return self.rays(*np.meshgrid(x, y))

    def project(self, d):
        """Pixel positions of ship directions; far off the picture if not visible."""
        a, b, c = d @ self.r, d @ self.u, d @ self.f; bad = np.zeros(len(d), bool)
        if self.kind == 'flat': bad = c < 1e-3; X, Y = a / np.where(bad, 1, c), b / np.where(bad, 1, c)
        elif self.kind == 'dome': t = np.arctan2(np.hypot(a, b), c); s = t / np.maximum(np.hypot(a, b), 1e-12); X, Y = a * s, b * s
        else:
            lat = np.arcsin(np.clip(b, -1, 1)); lon = np.arctan2(a, c); th = lat.copy()
            for _ in range(12): th -= (2 * th + np.sin(2 * th) - np.pi * np.sin(lat)) / np.maximum(2 + 2 * np.cos(2 * th), 1e-9)
            X, Y = 2 * math.sqrt(2) / np.pi * lon * np.cos(th), math.sqrt(2) * np.sin(th)
        x, y = X / self.pix + self.w / 2, self.h / 2 - Y / self.pix; return np.where(bad, -1e6, x), np.where(bad, -1e6, y)

    def omega(self, x, y):
        """Solid angle of one pixel."""
        X, Y = (np.asarray(x, float) - self.w / 2) * self.pix, (self.h / 2 - np.asarray(y, float)) * self.pix
        if self.kind == 'flat': return self.pix**2 * (1 + X * X + Y * Y)**-1.5
        if self.kind == 'dome': return self.pix**2 * np.sinc(np.minimum(np.hypot(X, Y), np.pi) / np.pi)
        return self.pix**2 + 0 * X


@njit(cache=True)
def splat(img, x, y, c, sig=.55):
    """Add points: c is light per pixel-area once spread. Each keeps its total."""
    h, w = img.shape[:2]
    for i in range(len(x)):
        if not (-4 < x[i] < w + 4 and -4 < y[i] < h + 4): continue
        px = x[i] - .5; py = y[i] - .5; ix = int(math.floor(px)); iy = int(math.floor(py)); n = 0.; W = np.empty((6, 6))
        for a in range(6):
            for b in range(6): W[a, b] = math.exp(-((iy + a - 2 - py)**2 + (ix + b - 2 - px)**2) / (2 * sig * sig)); n += W[a, b]
        for a in range(6):
            for b in range(6):
                q, p = iy + a - 2, ix + b - 2
                if 0 <= q < h and 0 <= p < w:
                    for k in range(3): img[q, p, k] += c[i, k] * W[a, b] / n


# ---- glare and film --------------------------------------------------------------------------------------------------------
def glare(img, pix, amount=1.):
    """Light scattered in the eye or lens from the true brightness of everything: a tight skirt and wings falling as
    1/theta^3 then 1/theta^2, the shape of the measured glare of the eye (Vos / Spencer 1995; amounts PRIOR), about 10% of all light."""
    h, w = img.shape[:2]; H, Wd = int(h * 1.5), int(w * 1.4); y = np.minimum(np.arange(H), H - np.arange(H))[:, None]; x = np.minimum(np.arange(Wd), Wd - np.arange(Wd))[None]
    t = np.hypot(x, y) * min(pix, 1.2e-3) * 57.3; k = np.zeros((H, Wd))
    for a, f in ((.055, lambda t: (t**2 + .06**2)**-1.5), (.04, lambda t: 1 / (t**2 + .35**2)), (.012, lambda t: np.exp(-t / 9.))): q = f(t); k += amount * a * q / q.sum()
    k[0, 0] += 1 - k.sum(); K = np.fft.rfft2(k); return np.stack([np.fft.irfft2(np.fft.rfft2(img[..., c], (H, Wd)) * K, (H, Wd))[:h, :w] for c in range(3)], -1).clip(0)


_MIX = np.array([[.80, .13, .07], [.09, .82, .09], [.07, .15, .78]])
def film(rgb):
    """Dye layers that see a little of each other's colour, then a toe and a long shoulder: brights go to white by themselves."""
    x = np.maximum(rgb @ _MIX.T, 1e-9); e = np.log2(x / .18); lo, hi = -8.5, 6.5; t = np.clip((e - lo) / (hi - lo), 0, 1); p = -lo / (hi - lo)
    s = lambda v: 1 / (1 + np.exp(-8.2 * (v - p))); d = (s(t) - s(0)) / (s(1) - s(0)); m = (s(p) - s(0)) / (s(1) - s(0)); d = d**(np.log(.42) / np.log(m)); y = d.mean(-1, keepdims=True); return np.clip(y + (d - y) * 1.7, 0, 1)


def develop(xyz, pix, stops=0., key=None, amount=1., white=5500.):
    """key: light level (cd/m2) printed at middle grey; None meters the glared picture.
    white: the light the film is balanced for, kelvin (daylight film). Returns display values and the key."""
    g = glare(np.nan_to_num(np.maximum(xyz, 0)), pix, amount); Y = g[..., 1]
    if key is None: key = np.exp(np.mean(np.log(np.clip(Y, np.percentile(Y, 30), np.percentile(Y, 99.5)) + 1e-30)))
    w = S.rgb(S.blackbody(white)); w = w / (w @ [.2126, .7152, .0722]); return film(S.rgb(g) / w * (.18 * 2.0**stops / key)), key


def survey(xyz, lo, hi):
    c = S.rgb(xyz); Y = np.maximum(c @ [.2126, .7152, .0722], 1e-30); v = np.clip(np.log(Y / lo) / np.log(hi / lo), 0, 1); return np.clip(c / Y[..., None] * v[..., None], 0, 1)


def save(path, img, xyz=None, note=None, png=True):
    from PIL import Image, ImageDraw, ImageFont
    q = np.clip(img, 0, 1) * 255 + np.random.default_rng(0).random(img.shape[:2])[..., None]; im = Image.fromarray(q.clip(0, 255).astype(np.uint8))
    if note: ImageDraw.Draw(im).text((24, im.height - 44), note, fill=(215, 215, 215), font=ImageFont.load_default(size=max(16, im.width // 80)), stroke_width=2, stroke_fill=(0, 0, 0))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); im.save(path)
    if xyz is not None: k = float(max(xyz.max(), 1e-30)) / 6e4; np.savez_compressed(os.path.splitext(path)[0] + '.linear.npz', xyz=(xyz / k).astype(np.float16), scale=k)
    return im
