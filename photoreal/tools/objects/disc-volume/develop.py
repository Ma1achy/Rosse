"""From linear light to a picture: glare, exposure, curve. Nothing here changes the light that was computed.

Glare: a fraction `a` of all light is spread by optics into wings falling as r^-2 (King 1971 aureole; 6-8% in good telescopes,
10-15% for an ordinary lens or an eye), on unclipped values. No threshold, no tint, energy kept.
Curve: one film-like S curve on brightness, hue kept, highlights rolling towards white. No asinh, no local lift."""
import numpy as np
from scipy import fft

LUMA = np.array([.2126, .7152, .0722])


def glare(im, a=.1, core=.0012, slope=2., near=.45):
    """core: radius (of picture width) where the wing flattens. near: part of the glare in a tight halo (r^-3.5) next to the light."""
    h, w = im.shape[:2]; H, W = fft.next_fast_len(2 * h), fft.next_fast_len(2 * w); y = np.minimum(np.arange(H), H - np.arange(H))[:, None]; x = np.minimum(np.arange(W), W - np.arange(W))[None]
    r2 = (x * x + y * y) / w**2; k1 = (1 + r2 / core**2)**(-slope / 2) * np.exp(-r2 / .5); k2 = (1 + r2 / (1.6 * core)**2)**-1.75; k = (1 - near) * k1 / k1.sum() + near * k2 / k2.sum(); K = fft.rfft2(k.astype(np.float32), workers=4); o = np.empty_like(im, np.float32)
    for c in range(3): o[..., c] = (1 - a) * im[..., c] + a * fft.irfft2(fft.rfft2(im[..., c].astype(np.float32), (H, W), workers=4) * K, (H, W), workers=4)[:h, :w]
    return np.maximum(o, 0)


def curve(x, contrast=.9, sat=1.6, top=.35):
    """Brightness (part brightest channel, part luminance) goes through y = n^c/(n^c + k); the hue is kept, so an orange stays orange instead of
    turning brown or yellow as it would channel by channel. `sat` lifts colour (1 = as computed, a choice of look); it falls to `top` in the highlights."""
    x = np.maximum(x, 1e-9); l = (x @ LUMA)[..., None]; n = .6 * x.max(-1, keepdims=True) + .4 * l; p = n**contrast; y = p / (p + .18**contrast * (1 / .18 - 1))
    o = np.maximum(1 + (x / l - 1) * (sat * (1 - y**5) + top * y**5), 0) * y * l / n; return np.clip(o + .3 * np.maximum(o.max(-1, keepdims=True) - 1, 0), 0, 1)


def srgb8(y):
    y = np.where(y < .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9)**(1 / 2.4) - .055); return (255 * np.clip(y, 0, 1) + np.random.default_rng(0).random(y.shape)).clip(0, 255).astype(np.uint8)


def meter(im, ev=1.7, floor=.02):
    """Exposure that puts the median lit disc pixel `ev` stops over middle grey."""
    l = im @ LUMA; t = l[l > floor * np.percentile(l, 99.5)]; return .18 * 2**ev / np.median(t) if t.size else 1.


def balance(im, amount=.8, exposure=1.):
    """White set on the light source itself, as an eye or an automatic camera does: von Kries gains (Bradford cone space) from the
    colour of the light in the frame. amount 0 = daylight film (6500 K white), 1 = the disc's own mean light is white."""
    x = im * exposure; l = x @ LUMA; w = np.minimum(l, 12.) / np.maximum(l, 1e-9); c = (x * w[..., None]).reshape(-1, 3).sum(0); c = c / (c @ LUMA)
    A = np.array([[.8951, .2664, -.1614], [-.7502, 1.7135, .0367], [.0389, -.0685, 1.0296]]) @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    g = ((A @ np.ones(3)) / (A @ c))**amount; m = np.linalg.inv(A) @ np.diag(g) @ A; return m / (LUMA @ m @ c)


def develop(im, sky=None, sky_ev=-7.6, ev=.9, a=.05, exposure=None, white=.1, **k):
    """sky_ev: where the mean sky sits, in stops from middle grey (free choice, always stated). Returns bytes, exposure."""
    e = meter(im, ev) if exposure is None else exposure
    if white: im = np.maximum(im @ balance(im, white, e).T, 0)
    x = glare(im * e, a) if a else im * e
    if sky is not None: x = x + glare(sky * .18 * 2**sky_ev, .05)
    return srgb8(curve(x, **k)), e
