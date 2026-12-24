"""Air, telescope, sensor and noise: kept small and in one file, so that the general chain (job `observe`, not on the remote on
24 Dec 2026) can replace it. Interface: Instrument, psf(), expose(), error(). Electrons throughout.
Values: SEARCH = read in a web-search extract on 24 Dec 2026; PRIOR = from memory, to be checked."""
import base, functools, numpy as np
from dataclasses import dataclass, replace
from scipy.special import j1
import stars as S


@dataclass(frozen=True)
class Instrument:
    name: str; band: int; pixel: float      # arcsec
    fwhm: float                             # arcsec; for space telescopes only used for blending, the PSF itself is computed
    zp: float                               # magnitude giving one electron a second
    texp: float; sky: float                 # s; mag per square arcsec
    read: float; dark: float; full: float   # electrons; e/s; electrons a pixel
    floor: float                            # least error, mag
    dia: float = 0.; hole: float = 0.; lam: tuple = ()      # m, share, microns: zero for the ground
    vega: bool = False


ROMAN = Instrument('Roman F146', S.W, .11, .14, 27.615, 67., 21.48, 12., .1, 6.8e5, .001, 2.36, .31, (.93, 2.0))
#   pixel, exposure (67 s), zero point 27.615 and sky 21.48 SEARCH; read noise, dark, floor PRIOR; full = 679e3 per pixel SEARCH (several reads, cycle 7)
ROMAN_BLUE = replace(ROMAN, name='Roman F087', band=S.Z, zp=26.387, texp=290., sky=22.1, lam=(.76, .98), fwhm=.11)
EUCLID = Instrument('Euclid VIS', S.E, .10, .14, 25.7, 400., 22.0, 3.2, .001, 2.0e5, .003, 1.2, .33, (.53, .92))      # pixel, width, 400 s, read noise SEARCH; rest PRIOR
OGLE = Instrument('OGLE-IV I', S.I, .26, 1.3, 24.1, 100., 19.2, 8., .001, 8.0e4, .004, vega=True)                       # pixel SEARCH; rest PRIOR
KMT = Instrument('KMTNet I', S.I, .40, 1.4, 24.6, 60., 19.2, 10., .001, 1.0e5, .005, vega=True)                         # 1.6 m SEARCH; rest PRIOR
RUBIN = Instrument('Rubin i', S.I, .20, .80, 27.9, 30., 20.4, 9., .2, 1.0e5, .005, vega=False)                           # PRIOR; magnitudes here AB = Vega + 0.43


def rate(ins, mag):
    """Electrons a second from a star of catalogue magnitude in the instrument's band."""
    return 10**(-.4 * (np.asarray(mag) + (.43 if ins is RUBIN else 0.) - ins.zp))


@functools.lru_cache(None)
def psf(ins, over=5, half=24):
    """Star image on a grid `over` times finer than the pixel, already averaged over one pixel. Sum over a pixel lattice is 1 for any phase.
    Space: Airy pattern with central hole, mean over the band (no struts, no ripple). Ground: Moffat, beta 3."""
    n = (2 * half + 1) * over; x = (np.arange(n) - n // 2) / over * ins.pixel; r = np.hypot(*np.meshgrid(x, x)); p = np.zeros_like(r)
    if ins.dia:
        jinc = lambda q: np.where(q < 1e-6, .5, j1(np.maximum(q, 1e-6)) / np.maximum(q, 1e-6))
        for lam in np.linspace(*ins.lam, 9): q = np.pi * ins.dia * r / 206264.806 / (lam * 1e-6); e = ins.hole; a = 2 * (jinc(q) - e * e * jinc(e * q)) / (1 - e * e); p += a * a / lam**2
    else: a = ins.fwhm / 2 / np.sqrt(2**(1 / 3) - 1); p = (1 + (r / a)**2)**-3.
    k = np.fft.rfft2(np.fft.ifftshift(p)); f = np.fft.fftfreq(n) * over; g = np.sinc(f); k = k * g[:, None] * g[None, :n // 2 + 1]     # pixel average
    p = np.maximum(np.fft.fftshift(np.fft.irfft2(k, (n, n))), 0); return p / p.sum() * over**2


def pixels(ins):
    """Noise-equivalent number of pixels, 1 / sum p^2, averaged over the star's place in the pixel."""
    p = psf(ins); o = 5; return float(1 / np.mean([(p[a::o, b::o]**2).sum() for a in range(o) for b in range(o)]))


def expose(ins, x, y, mag, shape, rng=None, gain=None, saturate=True):
    """Image in electrons. x, y in pixels; mag in the instrument's band; gain multiplies each star's light (lensing). rng None: no noise."""
    h, w = shape; o = 5; P = psf(ins, o); c = P.shape[0] // 2; R = 24; img = np.zeros((h + 2 * R + 2, w + 2 * R + 2)); f = rate(ins, mag) * ins.texp
    if gain is not None: f = f * gain
    ix, iy = np.floor(x + .5).astype(int), np.floor(y + .5).astype(int); sx, sy = np.rint((x - ix) * o).astype(int), np.rint((y - iy) * o).astype(int); ok = (ix > -R) & (iy > -R) & (ix < w + R) & (iy < h + R)
    faint = ok & (f < 200); r = 4                                     # faint stars need only the core of the image; light beyond it is put on evenly
    for s, rr in ((ok & ~faint, R - 1), (faint, r)):
        k = np.arange(-rr, rr + 1)
        for a in range(-2, 3):
            for b in range(-2, 3):
                t = np.where(s & (sx == a) & (sy == b))[0]
                if not len(t): continue
                q = P[np.ix_(c + k * o - b, c + k * o - a)]
                if rr == r: q = q / q.sum()
                np.add.at(img, (iy[t][:, None, None] + R + k[:, None], ix[t][:, None, None] + R + k[None, :]), f[t][:, None, None] * q)
    img = img[R:R + h, R:R + w] + (10**(-.4 * (ins.sky - ins.zp)) * ins.pixel**2 + ins.dark) * ins.texp
    if rng is not None: img = rng.poisson(img) + rng.normal(0, ins.read, img.shape)
    return np.minimum(img, ins.full) if saturate else img


def error(ins, mag, back=0.):
    """Share of the star's light that one exposure gets wrong (1 sigma), for PSF fitting. back: electrons a pixel a second of unresolved stars."""
    s = rate(ins, mag) * ins.texp; n = pixels(ins); b = (10**(-.4 * (ins.sky - ins.zp)) * ins.pixel**2 + ins.dark + back) * ins.texp + ins.read**2
    return np.sqrt(s + n * b) / s, s * psf(ins).max()                 # second value: brightest pixel, to test against `full`


def place(ins, mag, back=0.):
    """One-axis error of a star's place, mas, for one exposure (photon limit, plus a 1 per cent of a pixel floor, PRIOR)."""
    e, _ = error(ins, mag, back); return np.hypot(ins.fwhm / 2.355 * 1e3 * e, 10 * ins.pixel)
