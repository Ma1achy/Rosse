"""Pictures from the tracer: one sky, one disc rule, one exposure for every metric. NumPy, Numba, Pillow."""
import math
import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
import spacetimes as S, trace as T, orbits as O

# ---- colour: blackbody through the CIE observer (Gaussian fits of Wyman et al. 2013, PRIOR), linear sRGB ------
_l = np.arange(380., 781., 5.)


def _cie(l):
    g = lambda m, a, b: np.exp(-.5 * ((l - m) * np.where(l < m, 1 / a, 1 / b))**2)
    return np.stack([1.056 * g(599.8, 37.9, 31.) + .362 * g(442., 16., 26.7) - .065 * g(501.1, 20.4, 26.2),
                     .821 * g(568.8, 46.9, 40.5) + .286 * g(530.9, 16.3, 31.1), 1.217 * g(437., 11.8, 36.) + .681 * g(459., 26., 13.8)])


M = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])


def blackbody_rgb(T_, ref=6000.):
    """Linear RGB of a blackbody, 1 = luminance at `ref` K. Band light, so a shift is a change of temperature."""
    f = lambda t: (1 / (_l * 1e-3)**5 / np.expm1(np.minimum(14387.77 / (_l * 1e-3) / np.maximum(np.asarray(t, float)[..., None], 1.), 700))) @ _cie(_l).T
    return f(T_) @ M.T / f(ref)[1]


LT = np.geomspace(300, 3e5, 1200); LRGB = blackbody_rgb(LT)


def glow(t):
    x = np.log(np.clip(t, 301, 2.9e5) / 300) / np.log(1e3) * 1199; i = x.astype(int); f = (x - i)[..., None]; return LRGB[i] * (1 - f) + LRGB[i + 1] * f


# ---- the sky: a band of haze plus exact point stars ---------------------------------------------------------------
@njit(cache=False)
def _hash(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff) / 16777216.


@njit(cache=False)
def _noise(x, y, z, s):
    a = 0.; w = .5; f = 3.
    for o in range(6):
        X, Y, Z = x * f + 17.3 * o, y * f - 9.1 * o, z * f + 4.7 * o; i, j, k = math.floor(X), math.floor(Y), math.floor(Z); u, v, t = X - i, Y - j, Z - k
        u, v, t = u * u * (3 - 2 * u), v * v * (3 - 2 * v), t * t * (3 - 2 * t); q = 0.
        for c in range(8): q += _hash(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2), s) * (u if c & 1 else 1 - u) * (v if c & 2 else 1 - v) * (t if c & 4 else 1 - t)
        a += w * q; w *= .55; f *= 2.07
    return a


NP_ = np.array([-.13, .62, .77]); NP_ /= np.linalg.norm(NP_)  # pole of the band; tilted so that it crosses behind the hole


@njit(parallel=True, cache=False)
def haze(D, side, pole):
    o = np.zeros((D.shape[0], 3))
    for i in prange(D.shape[0]):
        x, y, z = D[i]; b = x * pole[0] + y * pole[1] + z * pole[2]; n = _noise(x, y, z, 3 + side); d = _noise(x * 1.7, y * 1.7, z * 1.7, 11 + side)
        g = math.exp(-(b / .2)**2) * (.35 + 1.3 * n * n) + .05 * n; dust = math.exp(-5 * max(d - .42, 0) * math.exp(-(b / .1)**2) * 3)
        c = (1., .93, .88) if side == 0 else (.45, .9, 1.)
        for k in range(3): o[i, k] = .2 * g * c[k] * dust**(.8 + (.18 * k if side == 0 else .1))
    return o


def star_catalogue(n=26000, seed=7, side=0, pole=NP_):
    r = np.random.default_rng(seed + side); d = r.normal(size=(2 * n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    keep = r.random(2 * n) < .3 + .7 * np.exp(-((d @ pole) / .25)**2); d = d[keep][:n]; f = .03 * r.random(len(d))**(-1 / 1.35); f = np.minimum(f, 25.)
    t = np.exp(r.normal(math.log(5800 if side == 0 else 11000), .35, len(d))); c = blackbody_rgb(t); c = np.maximum(c, 0); c /= (c @ [.2126, .7152, .0722])[:, None]
    return d, f[:, None] * c


@njit(cache=False)
def _cell(x, y, z, g): return int((x + 1) * .5 * (g - 1e-9)) * g * g + int((y + 1) * .5 * (g - 1e-9)) * g + int((z + 1) * .5 * (g - 1e-9))


def _grid(d, g=48):
    c = np.array([_cell(*v, g) for v in d]); o = np.argsort(c, kind='stable'); st = np.searchsorted(c[o], np.arange(g**3 + 1)); return o, st


@njit(parallel=True, cache=False)
def splat(D, ok, w, h, sd, sf, st, g, sigma, area, shift):
    """Point stars, one round image each: every pixel inverts its own local map to find stars whose image centre
    is within reach. Flux gains the area ratio (pixel solid angle / mapped solid angle); size never stretches."""
    out = np.zeros((h * w, 3)); R = 3.2 * sigma
    for q in prange(h * w):
        y, x = q // w, q % w
        if x < 1 or y < 1 or x > w - 2 or y > h - 2: continue
        if not (ok[q] and ok[q - 1] and ok[q + 1] and ok[q - w] and ok[q + w]): continue
        a = (D[q + 1] - D[q - 1]) / 2; b = (D[q + w] - D[q - w]) / 2; c = D[q]
        aa, bb, ab = (a * a).sum(), (b * b).sum(), (a * b).sum(); det = aa * bb - ab * ab
        if det <= 0: continue
        e = (R + .5) * (math.sqrt(aa) + math.sqrt(bb))
        if e > .4: continue  # squeezed images near the shadow: their light is in the haze mean
        gain = min(area / math.sqrt(det), 400.)
        lo = [max(int((c[k] - e + 1) * .5 * g), 0) for k in range(3)]; hi = [min(int((c[k] + e + 1) * .5 * g), g - 1) for k in range(3)]
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                for k in range(lo[2], hi[2] + 1):
                    ce = i * g * g + j * g + k
                    for s in range(st[ce], st[ce + 1]):
                        v = sd[s] - c; va, vb = (v * a).sum(), (v * b).sum(); px, py = (va * bb - vb * ab) / det, (vb * aa - va * ab) / det; r2 = px * px + py * py
                        if r2 < R * R and (sd[s] * c).sum() > 0:
                            f = math.exp(-r2 / 2 / sigma**2) / (2 * math.pi * sigma**2) * gain
                            for m in range(3): out[q, m] += f * sf[s, m] * shift[q]
    return out


class Sky:
    def __init__(self, n=26000):
        self.s = []
        for side in (0, 1):
            d, f = star_catalogue(n, side=side); o, st = _grid(d); self.s.append((d[o], f[o], st))


# ---- scene --------------------------------------------------------------------------------------------------------------
class Disc:
    """Steady thin disc of the metric itself: its own innermost orbit, orbital speed and dissipation. Same accretion
    rate everywhere, so colours and brightness may be compared. T = tk * F^(1/4)."""

    def __init__(self, m, rout=18., tk=38000., rin=None, still=False):
        self.m, self.rout, self.still = m, rout, still; self.rin = rin or O.inner_edge(m); rout = rout if still else O.outer_edge(m, self.rin, rout); self.r, self.w, self.ut, F, *_ = O.disc_table(m, rout, rin=self.rin)
        if still:  # no orbits exist (massless wormhole): matter held at rest, F ~ r^-3 from a chosen edge
            self.w = 0 * self.r; self.ut = np.array([(-m.cov((r + math.sqrt(r * r + 4 * m.P[0])) / 2)[0].real)**-.5 for r in self.r]); F = 1.5 / self.r**3 * (1 - np.sqrt(self.rin / self.r))
        self.T = tk * F**.25

    def light(self, rho, phi, pt, L, t):
        c = self.m.P[0]; r = rho - c / rho; f = lambda y: np.interp(r, self.r, y); g = 1 / (f(self.ut) * (pt + f(self.w) * L)); ok = (r > self.r[0]) & (r < self.r[-1])
        # faint spiral texture carried by the orbit, only to make the mapping readable
        n = 1 + .035 * np.sin(6 * np.log(np.maximum(r, .1)) * 3 + 2 * phi) + .02 * np.sin(23 * np.log(np.maximum(r, .1)) + 1.)
        e = np.clip((self.r[-1] - r) / 1.5, 0, 1); return np.where(ok[:, None], glow(np.maximum(g, 1e-3) * f(self.T) * n) * e[:, None], 0), ok


def _light(m, disc, sky, d, x, tol, nh, sf, t, frame, opaque, grid_, stars, kw):
    """Light along view directions d (n, 3). grid_ = (w, h, solid angle) adds point stars; None leaves them out."""
    Y = T.launch(m, x, d, t=t, frame=frame, **kw); c = m.P[0] if m.kind < 20 else 0; f = lambda q: (q + math.sqrt(q * q + 4 * c)) / 2; n = len(d)
    R = T.trace(m, Y, tol, nh=nh, disc=(f(disc.r[0]), f(disc.r[-1])) if disc else (0, 0), surface=sf or (0, 0), steps=3000)
    I = np.zeros((n, 3)); clear = np.ones(n, bool)
    if disc:
        for j in range(nh):
            H = R.hits[:, j]; on = clear & (H[:, 0] > 0)
            if on.any(): e, ok = disc.light(H[on, 0], H[on, 1], H[on, 3], H[on, 4], H[on, 2]); I[on] += e; k = np.nonzero(on)[0]; clear[k[ok]] = not opaque
    gs = 1 / np.maximum(Y[:, 4], 1e-9) if m.flat else np.ones(n); St = np.zeros((n, 3))
    for st, side in ((T.ESCAPED, 0), (T.FARSKY, 1)):
        ok = clear & (R.status == st)
        if not ok.any(): continue
        t0 = 5800. * gs; k = glow(t0) / glow(np.full(1, 5800.)); I[ok] += haze(R.dir[ok], side, POLES[side]) * k[ok]
        if grid_ and stars: w, h, area = grid_; q = sky.s[side]; St += stars * splat(R.dir, ok, w, h, *q, 48, .62, area, np.ones(n)) * k
    if sf: on = clear & (R.status == T.SURFACE); I[on] += glow(9000. * surface_shift(m, R, on, disc)) * surface_grid(R.y[on])
    return I, St, R, clear


POLES = [np.array([-.13, .62, .77]) / np.linalg.norm([-.13, .62, .77]), np.array([.9, .1, .42]) / np.linalg.norm([.9, .1, .42])]


def surface_shift(m, R, on, spin):
    """g for a surface at rest or turning rigidly (spin = m.surface_omega): 1/(u^t (p_t + Omega L))."""
    y = R.y[on]; w = getattr(m, 'surface_omega', 0.); L = y[:, 1] * y[:, 6] - y[:, 2] * y[:, 5]; r = np.linalg.norm(y[:, 1:4], axis=1); z = y[:, 3] / r
    ut = np.array([(lambda g: (-(g[0] + 2 * g[1] * w + g[2] * w * w).real)**-.5)(m.cov(a, b)) for a, b in zip(np.round(r, 2), np.round(z, 2))]); return 1 / (ut * (y[:, 4] + w * L))


def view(m, disc, sky, nx=1000, ny=600, half=22., r=50., inc=80., look=(0., 0.), frame='static', tol=1e-6, nh=3, dirs=None, surface=None, stars=1.6,
         opaque=True, t=0., phi=0., ss=3, x=None, **kw):
    """Linear light (ny, nx, 3). One ray a pixel, then ss x ss rays wherever neighbours differ (shadow and disc edges, thin rings)."""
    x = T.place(m, r, math.radians(inc), phi) if x is None else x
    dfun = dirs or (lambda w, h: T.image_dirs(w, h, half, r, look)); d = dfun(nx, ny); q = d[ny // 2 - 1:ny // 2 + 1, nx // 2 - 1:nx // 2 + 1]
    area = np.linalg.norm(np.cross(q[0, 1] - q[0, 0], q[1, 0] - q[0, 0])); a = (m, disc, sky)
    I, St, R, clear = _light(*a, d.reshape(-1, 3), x, tol, nh, surface, t, frame, opaque, (nx, ny, area), stars, kw)
    lum = 1 - np.exp(-(I @ [.2126, .7152, .0722])); k = (lum + 2. * R.status + 4. * clear).reshape(ny, nx); e = np.zeros((ny, nx), bool)
    dx = np.abs(np.diff(k, axis=1)) > .06; dy = np.abs(np.diff(k, axis=0)) > .06; e[:, 1:] |= dx; e[:, :-1] |= dx; e[1:] |= dy; e[:-1] |= dy; e = e.ravel()
    I = np.where(np.isfinite(I), I, 0)
    if ss > 1 and e.any():
        dd = dfun(nx * ss, ny * ss).reshape(ny, ss, nx, ss, 3).transpose(0, 2, 1, 3, 4).reshape(ny * nx, ss * ss, 3)[e]
        J, _, _, cl = _light(*a, dd.reshape(-1, 3), x, tol, nh, surface, t, frame, opaque, None, 0, kw)
        J = np.where(np.isfinite(J), J, 0); I[e] = J.reshape(-1, ss * ss, 3).mean(1); St[e] *= cl.reshape(-1, ss * ss).mean(1)[:, None]
    R.refined = e.mean(); return (I + St).reshape(ny, nx, 3), R


def surface_grid(y):
    n = y[:, 1:4] / np.linalg.norm(y[:, 1:4], axis=1)[:, None]; la = np.degrees(np.arcsin(n[:, 2])); lo = np.degrees(np.arctan2(n[:, 1], n[:, 0]))
    return np.where((np.abs((la + 7.5) % 15 - 7.5) < .8) | (np.abs((lo + 7.5) % 15 - 7.5) < .8), .25, 1.)[:, None]


# ---- output ----------------------------------------------------------------------------------------------------------------
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9)**(1 / 2.4) - .055)


def tone(v, ev=1.):
    v = np.maximum(v, 0) * ev; y = np.maximum(v @ [.2126, .7152, .0722], 1e-12)[..., None]; t = 1 - np.exp(-y); c = v * t / y; over = np.maximum(c.max(-1, keepdims=True) - 1, 0)
    k = np.where(over > 0, over / np.maximum(over + 1 - t, 1e-9), 0); c = c + (t - c) * k; c = c + (1 - c) * np.clip((np.log10(y) - .8) / 2, 0, 1); return Image.fromarray((srgb(c) * 255 + .5).astype(np.uint8))


def difference(a, b, ev=1.):
    """Signed difference of displayed luminance: orange brighter than Kerr, blue darker, black equal."""
    f = lambda v: 1 - np.exp(-np.maximum(v @ [.2126, .7152, .0722], 0) * ev); d = f(a) - f(b); u = np.clip(np.abs(d) * 1.4, 0, 1)[..., None]**.8
    c = np.where(d[..., None] > 0, np.array([1., .55, .15]), np.array([.2, .55, 1.])) * u; return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))


def font(px, bold=False):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''),):
        try: return ImageFont.truetype(f, px)
        except OSError: pass
    return ImageFont.load_default()


def label(im, title, sub=''):
    w, h = im.size; o = Image.new('RGB', (w, h + 58), '#161616'); o.paste(im, (0, 58)); d = ImageDraw.Draw(o); d.text((12, 6), title, fill='#f0f0f0', font=font(20, True)); d.text((12, 33), sub, fill='#a8a8a8', font=font(15)); return o


def grid(ims, cols, gap=10):
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; W = max(sum(i.width for i in r) + gap * (len(r) + 1) for r in rows); H = sum(max(i.height for i in r) + gap for r in rows) + gap
    o = Image.new('RGB', (W, H), '#0a0a0a'); y = gap
    for r in rows:
        x = gap
        for i in r: o.paste(i, (x, y)); x += i.width + gap
        y += max(i.height for i in r) + gap
    return o
