"""Blackbody light as an eye or camera takes it, and developing it.

Order is kept honest: linear light, then glare of the eye or lens, then a film
curve. EXACT: Planck, luminance integral. APPROXIMATE: colour matching functions
(Wyman, Sloan & Shirley 2013 lobes, from memory), glare wings, film curve.
"""
from __future__ import annotations
import numpy as np
import scipy.fft as sf
from PIL import Image, ImageDraw, ImageFont

HP, CC, KB = 6.62607015e-34, 299792458.0, 1.380649e-23
_L = np.arange(360, 831, 1.0)


def _g(m, a, b):
    return np.exp(-0.5 * ((_L - m) / np.where(_L < m, a, b)) ** 2)


CMF = np.stack([1.056 * _g(599.8, 37.9, 31.0) + 0.362 * _g(442.0, 16.0, 26.7) - 0.065 * _g(501.1, 20.4, 26.2),
                0.821 * _g(568.8, 46.9, 40.5) + 0.286 * _g(530.9, 16.3, 31.1),
                1.217 * _g(437.0, 11.8, 36.0) + 0.681 * _g(459.0, 26.0, 13.8)])
RGB = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])


def planck_lambda(lam_m, T):
    return 2 * HP * CC**2 / lam_m**5 / np.expm1(np.minimum(HP * CC / (lam_m * KB * T), 700))


def planck_nu(nu, T):
    """W m^-2 Hz^-1 sr^-1."""
    return 2 * HP * nu**3 / CC**2 / np.expm1(np.minimum(HP * nu / (KB * T), 700))


def xyz(T):
    """Tristimulus of a blackbody sky in cd/m^2 (Y is luminance)."""
    T = np.atleast_1d(np.asarray(T, float))
    B = planck_lambda(_L * 1e-9, T[:, None]) * 1e-9
    return 683.0 * B @ CMF.T


def rgb(T):
    """Linear sRGB in cd/m^2; out-of-gamut blue is clipped to zero."""
    return np.maximum(xyz(T) @ RGB.T, 0)


def luminance(T):
    return xyz(T)[:, 1]


_LT = np.linspace(np.log(300), np.log(60000), 4000)
_LUT = np.log(np.maximum(rgb(np.exp(_LT)), 1e-60))


def rgb_map(T):
    """rgb() for a whole image through a table (error < 1e-4)."""
    u = np.log(np.clip(T, 301, 59000))
    return np.exp(np.stack([np.interp(u, _LT, _LUT[:, c]) for c in range(3)], -1))


def glare(img, core=1.2, share=0.10, wide=1 / 60, wrap=False):
    """Scatter in lens or eye: a share of all light moved into (1 + r^2/a^2)^-1.5 wings.

    Works on true linear light, conserves it, and treats gas and stars alike."""
    h, w = img.shape[:2]
    p = 0 if wrap else h // 3
    a = np.pad(img, ((p, p), (p, p), (0, 0)), mode="edge") if p else img
    H, W = a.shape[:2]
    y, x = np.minimum(np.arange(H), H - np.arange(H))[:, None], np.minimum(np.arange(W), W - np.arange(W))[None]
    r2 = (x * x + y * y).astype(np.float32)
    k = np.exp(-r2 / (2 * core**2))
    k *= (1 - share) / k.sum()
    for f, s in ((wide / 4, 0.45), (wide, 0.35), (wide * 5, 0.20)):
        q = (1 + r2 / (f * h) ** 2) ** -1.5
        k += share * s * q / q.sum()
    fk = sf.rfft2(k, workers=4)
    out = np.stack([sf.irfft2(sf.rfft2(a[..., c], workers=4) * fk, a.shape[:2], workers=4) for c in range(3)], -1)
    return np.maximum(out[p:H - p or None, p:W - p or None], 0)


def film(img, exposure):
    """Camera-like curve per colour layer: a soft toe, a straight middle, a long
    shoulder. Orange light burns through yellow to white as its layers fill in turn;
    a few per cent of crosstalk stops pure colours from clipping. Linear in, sRGB out."""
    v = np.maximum(img * exposure, 0)
    Y = v @ np.array([0.2126, 0.7152, 0.0722])
    v = 0.985 * v + 0.015 * Y[..., None]
    p = v**1.65                       # mid-slope of negative and print together
    o = p / (p + 0.32)
    return np.where(o <= 0.0031308, 12.92 * o, 1.055 * o ** (1 / 2.4) - 0.055)


def save(path, img, seed=0):
    """8-bit colour with a half-step of dither, so smooth skies do not band."""
    d = np.random.default_rng(seed).random(img.shape) - 0.5
    Image.fromarray(np.clip(img * 255 + d + 0.5, 0, 255).astype(np.uint8)).save(path)


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def label(img, items):
    """items: (x, y, text, size, colour 0..1, anchor). img 0..1, returns the same."""
    h, w = img.shape[:2]
    out = np.array(img, float)
    for edge in (True, False):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x, y, t, s, c, a in items:
            col = ((0, 0, 0, 170) if sum(c) > 1 else (255, 255, 255, 60)) if edge else (*(int(255 * v) for v in c), 255)
            d.text((x, y), t, font=font(s), fill=col, anchor=a, stroke_width=max(1, s // 12) if edge else 0, stroke_fill=col)
        m = np.asarray(im) / 255.0
        out = out * (1 - m[..., 3:]) + m[..., :3] * m[..., 3:]
    return out
