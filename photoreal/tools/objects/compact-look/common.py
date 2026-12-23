"""Shared parts: hashing, noise, spectra by band, the sky, telescope glare and film. NumPy, with Numba for speed.

Light is linear everywhere until `develop`. Two band sets are used:
  eye   linear sRGB in cd/m2, from the CIE observer;
  xray  three X-ray (or gamma) bands shown as red, green, blue, each scaled so that a chosen temperature is white.
A blackbody of temperature T seen with frequency ratio g is exactly a blackbody of g T, so shifts are table look-ups.
"""
import os, sys
import numpy as np
from numba import njit, prange

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'compact-objects'))
import units as U

FAST = dict(fastmath=True, cache=True, error_model='numpy')
inl = njit(inline='always', **FAST)
jit = njit(**FAST)
par = njit(parallel=True, fastmath=True, cache=True, error_model='numpy')


# ---- hashing and noise ------------------------------------------------------------------------------------------------
@inl
def hash3(i, j, k, s):
    h = (np.uint32(i) * np.uint32(0x8da6b343)) ^ (np.uint32(j) * np.uint32(0xd8163841)) ^ (np.uint32(k) * np.uint32(0xcb1ab31f)) ^ (np.uint32(s) * np.uint32(0x9e3779b1))
    h = np.uint32(h ^ (h >> np.uint32(15))); h = np.uint32(h * np.uint32(0x2c1b3c6d))
    h = np.uint32(h ^ (h >> np.uint32(12))); h = np.uint32(h * np.uint32(0x297a2d39))
    return np.uint32(h ^ (h >> np.uint32(15)))


@inl
def rnd(i, j, k, s): return hash3(i, j, k, s) * 2.3283064e-10


@inl
def _corner(i, j, k, s, x, y, z):
    h = hash3(i, j, k, s)
    gx = (h & np.uint32(1023)) * (2 / 1023.) - 1; gy = ((h >> np.uint32(10)) & np.uint32(1023)) * (2 / 1023.) - 1; gz = ((h >> np.uint32(20)) & np.uint32(1023)) * (2 / 1023.) - 1
    return gx * x + gy * y + gz * z


@jit
def noise(x, y, z, s):
    """Gradient noise, zero mean, rms about 0.25 before the factor, 1 after."""
    i = np.floor(x); j = np.floor(y); k = np.floor(z); fx = x - i; fy = y - j; fz = z - k
    i = np.int64(i); j = np.int64(j); k = np.int64(k)
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10); v = fy * fy * fy * (fy * (fy * 6 - 15) + 10); w = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    a = _corner(i, j, k, s, fx, fy, fz); b = _corner(i + 1, j, k, s, fx - 1, fy, fz)
    c = _corner(i, j + 1, k, s, fx, fy - 1, fz); d = _corner(i + 1, j + 1, k, s, fx - 1, fy - 1, fz)
    e = _corner(i, j, k + 1, s, fx, fy, fz - 1); f = _corner(i + 1, j, k + 1, s, fx - 1, fy, fz - 1)
    g = _corner(i, j + 1, k + 1, s, fx, fy - 1, fz - 1); h = _corner(i + 1, j + 1, k + 1, s, fx - 1, fy - 1, fz - 1)
    ab = a + (b - a) * u; cd = c + (d - c) * u; ef = e + (f - e) * u; gh = g + (h - g) * u
    p = ab + (cd - ab) * v; q = ef + (gh - ef) * v
    return (p + (q - p) * w) * 5.20


@jit
def fbm(x, y, z, s, octaves, gain=0.5):
    """Sum of octaves, unit variance whatever the count (each octave independent)."""
    a = 1.0; t = 0.0; n = 0.0
    for o in range(octaves):
        t += a * noise(x, y, z, s + 101 * o); n += a * a
        x = x * 2.03 + 17.1; y = y * 2.03 + 5.3; z = z * 2.03 + 9.7; a *= gain
    return t / np.sqrt(n)


@jit
def ridge(x, y, z, s, octaves, gain=0.55):
    """Thin bright threads: 1 on the zero sheets of noise, falling fast. Range 0 to 1."""
    a = 1.0; t = 0.0; n = 0.0; w = 1.0
    for o in range(octaves):
        r = max(0.0, 1 - abs(noise(x, y, z, s + 131 * o)) * 0.9); r = r * r * r * w
        t += a * r; n += a; w = min(1.0, r * 1.6 + .15)
        x = x * 2.07 + 3.1; y = y * 2.07 + 11.3; z = z * 2.07 + 7.7; a *= gain
    return t / n


@inl
def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)


# ---- turbulence that shears but never winds up ------------------------------------------------------------------------
@jit
def shear(x, y, z, r, om, t, f, octv, gain, seed, life):
    """Noise carried by a differentially turning flow, unit variance, at any t with no history. Rings of 0.35 in ln r and
    two overlapping lifetimes each; weights sin and cos keep the variance constant. `om` is the angular speed at r = 1."""
    w = .35; q = np.log(r) / w; i = np.floor(q); fr = q - i; out = 0.
    for a in range(2):
        ring = i + a; wr = np.cos(fr * np.pi / 2) if a == 0 else np.sin(fr * np.pi / 2)
        if wr < .001: continue
        rc = np.exp(ring * w); T = life * 2 * np.pi / (om * rc**-1.5); ph0 = rnd(int(ring), 5, 7, seed)
        for m in range(2):
            u = t / T + ph0 + .5 * m; k = np.floor(u); u -= k; wt = np.sin(np.pi * u)
            if wt < .001: continue
            sd = seed + int(hash3(int(ring), int(k), m, seed) & np.uint32(0xffff)); an = -om * (r**-1.5) * (u + .35) * T + 6.283 * rnd(int(ring), int(k), m + 9, seed)
            c = np.cos(an); s = np.sin(an); X = (c * x - s * y) / rc; Y = (s * x + c * y) / rc; out += wr * wt * fbm(X * f, Y * f, z, sd, octv, gain)
    return out


# ---- spectra ----------------------------------------------------------------------------------------------------------
LT0, LT1, NT = 2.7, 10.5, 1600
_lt = np.linspace(LT0, LT1, NT)


def eye_table():
    """log of linear sRGB (cd/m2) of a blackbody against log T, gamut-mapped at fixed luminance."""
    rgb = U.rgb_of(U.xyz_of(U.planck_nu(U._NU, 10.0**_lt[:, None])))
    return np.log(np.maximum(rgb, 1e-280))


def xray_table(bands, white_kev):
    """log band light (erg/s/cm2/sr) with each band scaled so a blackbody of kT = white_kev is neutral."""
    out = np.zeros((NT, 3)); T = 10.0**_lt
    for b, (lo, hi) in enumerate(bands):
        e = np.geomspace(lo, hi, 60); nu = e * U.KEV / U.H
        f = lambda t: np.trapezoid(U.planck_nu(nu, np.asarray(t)[..., None]), nu, axis=-1)
        out[:, b] = f(T) / f(np.array(white_kev * U.KEV / U.KB))
    y = np.trapezoid(U.planck_nu(nu, white_kev * U.KEV / U.KB), nu)
    return np.log(np.maximum(out * y, 1e-280))


@inl
def light(tab, t):
    """Three-band blackbody light at t kelvin."""
    l = (np.log10(max(t, 502.)) - LT0) * ((NT - 1) / (LT1 - LT0)); i = min(max(int(l), 0), NT - 2); f = l - i
    return (np.exp(tab[i, 0] * (1 - f) + tab[i + 1, 0] * f), np.exp(tab[i, 1] * (1 - f) + tab[i + 1, 1] * f), np.exp(tab[i, 2] * (1 - f) + tab[i + 1, 2] * f))


# ---- sky --------------------------------------------------------------------------------------------------------------
def _basis(pole=(.35, -.5, .79), centre=(-.8, .3, 0)):
    p = np.array(pole) / np.linalg.norm(pole); c = np.array(centre) - np.dot(centre, p) * p; c /= np.linalg.norm(c)
    return np.stack([c, np.cross(p, c), p])


GAL = _basis()


class Sky:
    """A made-up star field with the Milky Way's counts: N(>F) as F^-1.1 flattening to F^-0.7, thicker toward a plane.
    Points stay points; the unresolved rest is a diffuse band with dust. Relative light: 1 = a magnitude 0 star."""

    def __init__(self, n=140000, seed=5, gal=None):
        g = np.random.default_rng(seed); self.gal = GAL if gal is None else gal
        n1 = int(n * .62); l = g.uniform(-np.pi, np.pi, n); s = np.where(np.arange(n) < n1, np.sin(np.clip(g.laplace(0, .11, n), -1.5, 1.5)), g.uniform(-1, 1, n))
        l[:n1] = np.where(g.random(n1) < .45, g.normal(0, .75, n1), l[:n1]); c = np.sqrt(np.maximum(1 - s * s, 0))
        self.dir = np.stack([c * np.cos(l), c * np.sin(l), s], -1) @ self.gal
        mag = 10.5 + np.log10(np.maximum(g.random(n), 1e-9)) / .5; self.flux = 10**(-.4 * np.maximum(mag, -1.))
        lt = np.clip(g.normal(3.74, .11, n) + .09 * (g.random(n) < .12) * g.random(n) * 6, 3.5, 4.45)
        rgb = U.rgb_of(U.blackbody_xyz(10**lt)); self.rgb = rgb / (rgb @ [.2126, .7152, .0722])[:, None]

    def turned(self, a):
        """The same sky seen from a frame that has turned by angle a about +z."""
        c, n = np.cos(a), np.sin(a); R = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]]); o = object.__new__(Sky); o.gal, o.dir, o.flux, o.rgb = self.gal @ R, self.dir @ R, self.flux, self.rgb; return o

    def project(self, cam, lens=None):
        """Sum of star images on the pixel grid, light per pixel. lens(beta) -> list of (theta, gain) or None."""
        out = np.zeros((cam.h, cam.w, 3)); d = self.dir
        for th, sgn, gain in ([(None, 1, 1.)] if lens is None else lens):
            if lens is None: v, f = d, self.flux
            else:
                ax = cam.axis; cb = d @ ax; beta = np.arccos(np.clip(cb, -1, 1)); side = d - cb[:, None] * ax; side /= np.maximum(np.linalg.norm(side, axis=1), 1e-12)[:, None]
                t = th(beta); m = gain(beta); ok = np.isfinite(t); t = np.where(ok, t, 0)
                v = np.cos(t)[:, None] * ax + sgn * np.sin(t)[:, None] * side; f = np.where(ok, self.flux * np.minimum(m, 400), 0)
            z = v @ cam.f; good = z > .05; X = (v @ cam.r) / np.where(good, z, 1) / cam.pix + cam.w / 2; Y = cam.h / 2 - (v @ cam.u) / np.where(good, z, 1) / cam.pix
            good &= (X > -3) & (X < cam.w + 3) & (Y > -3) & (Y < cam.h + 3) & (f > 0); X, Y, F, K = X[good] - .5, Y[good] - .5, f[good], self.rgb[good]
            ix, iy = np.floor(X).astype(int), np.floor(Y).astype(int); s2 = .62**2
            for a in range(-2, 4):
                for b in range(-2, 4):
                    w = np.exp(-((ix + a - X)**2 + (iy + b - Y)**2) / (2 * s2)) / (2 * np.pi * s2); o = (ix + a >= 0) & (ix + a < cam.w) & (iy + b >= 0) & (iy + b < cam.h)
                    np.add.at(out, (iy[o] + b, ix[o] + a), (F * w)[o][:, None] * K[o])
        return out


@jit
def milky(dx, dy, dz, g, out):
    """Diffuse starlight per steradian in units of magnitude-0 stars: disc, bulge and dust lanes."""
    x = g[0, 0] * dx + g[0, 1] * dy + g[0, 2] * dz; y = g[1, 0] * dx + g[1, 1] * dy + g[1, 2] * dz; z = g[2, 0] * dx + g[2, 1] * dy + g[2, 2] * dz
    w = z + .035 * noise(x * 2.1, y * 2.1, z * 2.1, 71); core = max(x, 0.)
    disc = np.exp(-abs(w) / (.085 + .10 * core**6)) * (.45 + .9 * core**2 + 2.4 * np.exp(-(1 - x) * 9))
    cloud = np.exp(.55 * fbm(x * 5, y * 5, z * 8, 72, 5, .6)); halo = .035
    dust = max(0., fbm(x * 4.2 + 3, y * 4.2, z * 9, 73, 6, .6) + 1.15 - abs(z + .012) * 17)
    a = 1.5 * dust * np.exp(-abs(z) * 9); v = 150 * (disc * cloud + halo)
    out[0] = v * 1.10 * np.exp(-a * .78); out[1] = v * 1.0 * np.exp(-a); out[2] = v * .92 * np.exp(-a * 1.28)


# ---- camera -----------------------------------------------------------------------------------------------------------
class Camera:
    def __init__(self, eye, target=(0, 0, 0), fov=40., w=1600, h=900, up=(0, 0, 1)):
        self.eye = np.asarray(eye, float); f = np.asarray(target, float) - self.eye; self.f = f / np.linalg.norm(f)
        r = np.cross(self.f, np.asarray(up, float)); self.r = r / np.linalg.norm(r); self.u = np.cross(self.r, self.f)
        self.w, self.h = w, h; self.pix = 2 * np.tan(np.radians(fov) / 2) / w; self.axis = -self.eye / np.linalg.norm(self.eye)

    def pack(self): return np.concatenate([self.eye, self.f, self.r, self.u, [self.pix]])


# ---- detector ---------------------------------------------------------------------------------------------------------
def glare_kernel(h, w, wings=.25, r0=1.8, slope=2.25, haze=.03):
    """Telescope or eye spread: a one-pixel core, `wings` of the light in a halo falling as r^-slope, and a wide haze.
    The published eye spread falls as theta^-3 near and theta^-2 far; 2.4 is a middle value. Sums to 1 on the padded grid."""
    y = np.minimum(np.arange(h), h - np.arange(h))[:, None]; x = np.minimum(np.arange(w), w - np.arange(w))[None]; r2 = (x * x + y * y).astype(float)
    a = (r2 + r0 * r0)**(-slope / 2); a /= a.sum(); b = np.exp(-r2 / (2 * (.08 * h)**2)); b /= b.sum()
    k = wings * a + haze * b; k[0, 0] += 1 - wings - haze; return k


def glare(img, scale=1., **k):
    h, w = img.shape[:2]; H, W = h + h // 2, w + h // 2; K = np.fft.rfft2(glare_kernel(H, W, r0=1.6 * scale, **k))
    return np.stack([np.maximum(np.fft.irfft2(np.fft.rfft2(img[..., c], (H, W)) * K, (H, W))[:h, :w], 0) for c in range(3)], -1)


_MIX = np.array([[.86, .10, .04], [.07, .87, .06], [.05, .11, .84]])  # dye overlap: bright colour leaks to its neighbours, so highlights go white
_UN = np.linalg.inv(_MIX * .55 + np.eye(3) * .45)


def film(x):
    """A film-like curve per dye layer on linear light with mid grey at 0.18: soft toe, long shoulder."""
    y = np.maximum(x @ _MIX.T, 0); e = np.log2(y / .18 + 1e-9); lo, hi = -9., 6.; t = np.clip((e - lo) / (hi - lo), 0, 1)
    p = (0 - lo) / (hi - lo); s = 4.6; f = lambda v: 1 / (1 + np.exp(-s * 2.0 * (v - p)))
    d = (f(t) - f(0)) / (f(1) - f(0)); d = d**1.55; m = ((f(p) - f(0)) / (f(1) - f(0)))**1.55
    return np.clip((d**(np.log(.40) / np.log(m))) @ _UN.T, 0, 1)


def develop(img, white, flare=True, scale=1., **k):
    """Linear light to 8-bit-ready display values. `white` is the light level printed at 80% grey times five."""
    x = np.nan_to_num(np.maximum(img, 0)) / white
    return film(glare(x, scale, **k) if flare else x)


def survey(img, lo, hi):
    """Survey-style stretch, for second pictures only."""
    l = img @ np.array([.2126, .7152, .0722]); v = np.clip(np.log10(np.maximum(l, 1e-300) / lo) / np.log10(hi / lo), 0, 1); return np.clip(img / np.maximum(l, 1e-300)[..., None] * v[..., None], 0, 1)


def save(path, rgb, lin=None, note=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + np.random.default_rng(0).random(rgb.shape)).clip(0, 255).astype(np.uint8))
    if note:
        d = ImageDraw.Draw(im); d.text((22, im.height - 40), note, fill=(200, 200, 200), font=ImageFont.load_default(size=18), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path)
    if lin is not None: np.savez_compressed(os.path.splitext(path)[0] + '.npz', rgb=lin.astype(np.float16) if lin.max() < 6e4 else (lin / lin.max() * 6e4).astype(np.float16), scale=1. if lin.max() < 6e4 else lin.max() / 6e4)
