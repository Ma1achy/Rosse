"""From linear light to a picture: glare, exposure, curve. Nothing here changes the light that was computed.

Glare: a fraction `a` of all light is spread by optics into wings falling as r^-2 (King 1971 aureole; 6-8% in good telescopes,
10-15% for an ordinary lens or an eye), on unclipped values. No threshold, no tint, energy kept.
Curve: one film-like S curve on brightness, hue kept, highlights rolling towards white. No asinh, no local lift."""
import numpy as np
from scipy import fft

LUMA = np.array([.2126, .7152, .0722])


def glare(im, a=.1, core=.0012, slope=2., near=.8):
    """core: radius (of picture width) where the wing flattens. near: part of the glare in a tight halo (r^-3.5) next to the light."""
    h, w = im.shape[:2]; H, W = fft.next_fast_len(2 * h), fft.next_fast_len(2 * w); y = np.minimum(np.arange(H), H - np.arange(H))[:, None]; x = np.minimum(np.arange(W), W - np.arange(W))[None]
    r2 = (x * x + y * y) / w**2; k1 = (1 + r2 / core**2)**(-slope / 2) * np.exp(-r2 / .5); k2 = (1 + r2 / (1.6 * core)**2)**-1.75; k = (1 - near) * k1 / k1.sum() + near * k2 / k2.sum(); K = fft.rfft2(k.astype(np.float32), workers=4); o = np.empty_like(im, np.float32)
    for c in range(3): o[..., c] = (1 - a) * im[..., c] + a * fft.irfft2(fft.rfft2(im[..., c].astype(np.float32), (H, W), workers=4) * K, (H, W), workers=4)[:h, :w]
    return np.maximum(o, 0)


_M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
_M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])


def lift(y, k):
    """Colour strength times k at the same hue and lightness (Oklab, Ottosson 2020). Out-of-range colours are pulled back towards grey, not clipped,
    so an orange stays orange."""
    q = np.cbrt(np.maximum(y, 0) @ _M1.T) @ _M2.T; i2, i1 = np.linalg.inv(_M2).T, np.linalg.inv(_M1).T; back = lambda c: np.concatenate([q[..., :1], q[..., 1:] * c], -1) @ i2
    lo, hi = np.zeros(y.shape[:-1] + (1,)), np.broadcast_to(k, y.shape[:-1] + (1,)).copy(); hi0 = hi.copy(); ok = lambda c: (lambda r: ((r > -1e-3) & (r < 1.001)).all(-1, keepdims=True))((back(c)**3) @ i1); full = ok(hi0)
    for _ in range(9): m = (lo + hi) / 2; g = ok(m); lo = np.where(g, m, lo); hi = np.where(g, hi, m)
    return np.clip((back(np.where(full, hi0, lo))**3) @ i1, 0, 1)


def curve(x, contrast=1.2, sat=1., top=1., toe=.02, deep=1.5, film=0.):
    """Brightness (part brightest channel, part luminance) goes through y = n^c/(n^c + k); the ratio of the channels is kept. `sat` then lifts colour
    at constant hue (1 = as computed; a choice of look), easing to `top` in the highlights. `toe` lets the darkest glare fall to black, as film does.
    `film`: share of the picture that comes from a curve on each channel by itself (0: the hue-keeping curve).
    `deep`: ratios between the channels are raised to this power, as the colour couplers of film do (1 = as computed; a choice of look). Neutral light stays
    neutral and orange goes redder, where a lift in Oklab turned every orange into one amber. It eases off in the highlights."""
    x = np.maximum(x, 1e-9); l = (x @ LUMA)[..., None]; n0 = .6 * x.max(-1, keepdims=True) + .4 * l; n = n0 * n0 / (n0 + toe); p = n**contrast; y = p / (p + .18**contrast * (1 / .18 - 1))
    warm = x[..., :1] >= x[..., 2:]; deep = np.where(warm, deep, 1.)       # couplers deepen warm light only: blue-white heat stays near white
    if film:                                             # each dye layer has its own curve, as in film: red fills first, then green, then blue, so growing light runs red, orange, yellow, white
        f = lambda v: v**contrast / (v**contrast + .18**contrast * (1 / .18 - 1)); m = x.max(-1, keepdims=True); z = f(m * (x / m)**deep * (n / n0))
    if np.any(deep != 1): m = x.max(-1, keepdims=True); q = m * (x / m)**(deep * (1 - y**4) + y**4); x = q; n0 = .6 * m + .4 * (q @ LUMA)[..., None]
    o = x / n0 * y; o = np.clip(o + .3 * np.maximum(o.max(-1, keepdims=True) - 1, 0), 0, 1)
    if film: o = (1 - film) * o + film * z
    return o if sat == 1 == top else lift(o, sat * (1 - y**5) + top * y**5)


def srgb8(y):
    y = np.where(y < .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9)**(1 / 2.4) - .055); return (255 * np.clip(y, 0, 1) + np.random.default_rng(0).random(y.shape)).clip(0, 255).astype(np.uint8)


def meter(im, ev=1.7, floor=.02):
    """Exposure that puts the median lit disc pixel `ev` stops over middle grey."""
    l = im @ LUMA; t = l[l > floor * np.percentile(l, 99.5)]; return .18 * 2**ev / np.median(t) if t.size else 1.


def high(im, at=6., pct=99.):
    """Exposure that puts the `pct` percentile of the light `at` times over white: blazing parts are meant to burn out, as in a photograph of a fire."""
    l = im @ LUMA; return at / max(np.percentile(l, pct), 1e-30)


def balance(im, amount=.8, exposure=1.):
    """White set on the light source itself, as an eye or an automatic camera does: von Kries gains (Bradford cone space) from the
    colour of the light in the frame. amount 0 = daylight film (6500 K white), 1 = the disc's own mean light is white."""
    x = im * exposure; l = x @ LUMA; w = np.minimum(l, 12.) / np.maximum(l, 1e-9); c = (x * w[..., None]).reshape(-1, 3).sum(0); c = c / (c @ LUMA)
    A = np.array([[.8951, .2664, -.1614], [-.7502, 1.7135, .0367], [.0389, -.0685, 1.0296]]) @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    g = ((A @ np.ones(3)) / (A @ c))**amount; m = np.linalg.inv(A) @ np.diag(g) @ A; return m / (LUMA @ m @ c)


def kelvin(t):
    """Gains of a camera whose white is set to a blackbody of t kelvin (von Kries, Bradford): a fixed setting, the same for every picture."""
    import link, units as U
    c = U.rgb_of(U.blackbody_xyz(np.array([float(t)])))[0]; return balance((c / c.max())[None, None], 1.)


def develop(im, sky=None, sky_ev=-7.6, ev=2.4, a=.01, exposure=None, at=None, soft=.5, white=0., gains=None, core=.0012, near=.8, **k):
    """soft: spread (pixels, sigma) of the sharpest point the lens can make, put on before the film sees the light, so that very bright edges do not show stairs. sky_ev: where the mean sky sits, in stops from middle grey (free choice, always stated). Returns bytes, exposure."""
    e = exposure if exposure is not None else high(im, at) if at else meter(im, ev)
    if gains is None and white: gains = kelvin(white) if white > 100 else balance(im, white, e)      # over 100: kelvin
    if gains is not None: im = np.maximum(im @ gains.T, 0)
    x = im * e
    if soft: from scipy.ndimage import gaussian_filter; x = gaussian_filter(x, (soft, soft, 0))
    x = glare(x, a, core, near=near) if a else x
    if sky is not None: x = x + glare(sky * .18 * 2**sky_ev, .02)
    return srgb8(curve(x, **k)), e
