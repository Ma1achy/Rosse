"""Whole planets from space. Every pixel is air + cloud + ground at its own star and view angle, from the solved tables of cheap.py.
APPROXIMATE: clouds are plane-parallel columns with height used for shading and cast shadows; the marched view is scenes.py."""
import os, sys
import numpy as np
from numba import njit, prange
from scipy.ndimage import map_coordinates
import cheap, worlds, earthlike as EL, giant
from optics import *
from weather import lonlat_grid, DAY, unit

CACHE = os.environ.get('ROSSE_AIR_CACHE', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'rosse-air')); os.makedirs(CACHE, exist_ok=True)

class Saved(cheap.Sky):
    """A solved sky kept on disc."""
    def __init__(self, key, make, lam):
        f = f'{CACHE}/{key}-{lam:.4f}.npz'; self.key = f
        if os.path.exists(f):
            z = np.load(f); self.__dict__.update({k: (float(z[k]) if z[k].ndim == 0 else z[k]) for k in z.files}); return
        super().__init__(make(), lam, n_mu=40, up=6, around=4)
        keep = 'r sca ext P Q ext2 tau2 om g3 A ax at tauT M Gd E'.split(); tmp = f'{f[:-4]}.{os.getpid()}.npz'; np.savez(tmp, **{k: getattr(self, k) for k in keep}); os.replace(tmp, f)

TAUS = (0., .4, 1.5, 5., 15., 45., 130.)
def cloudy(tau, high, lam):
    def make():
        w = worlds.earth(aod=.07, ground=[[.5, 0.]])
        if tau: w.particles.append(worlds.Particles('cloud', tau, worlds.slab(*((8500, 11500) if high else (900, 2200)), 100), (10., .1, 1.333, 0.) if not high else (22., .15, 1.31, 0.)))
        return w
    return Saved(f'earth-{tau}-{int(high)}', make, lam)

_discs = {}
def disc_of(sky, sun):
    """One table per solved sky and phase angle, kept for the run."""
    k = (sky.key, tuple(np.round(sun, 9)))
    if k not in _discs: _discs[k] = Disc(sky, sun)
    return _discs[k]

class Disc:
    """Radiance per unit star irradiance across a sphere seen from far away, one table per sky, for one phase angle."""
    def __init__(self, sky, sun, n=224):
        self.n = n; q = np.linspace(-1, 1, n); u, v = np.meshgrid(q, q); r = np.hypot(u, v); k = np.minimum(1, .9995 / np.maximum(r, 1e-9)); u, v = u * k, v * k
        top = sky.r[-1]; o = np.stack([u * sky.r[0], v * sky.r[0], np.full(u.shape, 3 * top)], -1).reshape(-1, 3)
        I, _ = sky.radiance(o, np.array([0., 0., -1.]), sun); self.I = (I / sky.E).reshape(n, n)
    def __call__(self, u, v): return map_coordinates(self.I, [(v + 1) / 2 * (self.n - 1), (u + 1) / 2 * (self.n - 1)], order=1, mode='nearest')

def camera(lon, lat, roll=0.):
    """Rows: right, up, toward the viewer, for a viewer far above lon, lat (degrees)."""
    f = unit(lon, lat); r = np.cross([0, 0, 1.], f); r /= np.linalg.norm(r); u = np.cross(f, r); c, s = np.cos(roll), np.sin(roll); return np.stack([c * r + s * u, -s * r + c * u, f])
def star_dir(phase, tilt=0.):
    """Star direction in the camera's axes for a phase angle (degrees); positive phases light the right side."""
    a, t = np.radians(phase), np.radians(tilt); return np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)])

@njit(parallel=True, cache=True)
def cast_shadows(h, u, v, s, size, step_px, n):
    """Light reaching the cloud or ground at each pixel past taller neighbours. h: height (radii), seen face on."""
    H, W = h.shape; out = np.ones((H, W), np.float32)
    for j in prange(H):
        for i in range(W):
            x, y = u[j, i], v[j, i]; r2 = x * x + y * y
            if r2 >= .9999: continue
            z = np.sqrt(1 - r2); mu = x * s[0] + y * s[1] + z * s[2]
            if mu < -.06: continue
            t = 1.
            for k in range(1, n + 1):
                d = k * step_px * size; a, b, c = x * (1 + h[j, i]) + s[0] * d, y * (1 + h[j, i]) + s[1] * d, z * (1 + h[j, i]) + s[2] * d
                R = np.sqrt(a * a + b * b + c * c); g = R - 1; q = int(round((a / R - u[0, 0]) / size)); w = int(round((b / R - v[0, 0]) / size))
                if g > .0028 or q < 0 or w < 0 or q >= W or w >= H: break
                over = h[w, q] - g
                if over > 0: t = min(t, max(0., 1 - over / 2.5e-4))
            out[j, i] = t
    return out

def grid(px, half):
    a = (np.arange(px) + .5) / px * 2 * half - half; return np.meshgrid(a, -a)

def earth_globe(px=1100, lon=0., lat=15., phase=35., tilt=12., t=20 * DAY, seed=11, half=1.03, ss=2, lams=LAM, center=(0., 0.), clouds=True, trace_grid=1536):
    """Radiance image [px, px, wavelength]. half: half-width of the frame in planet radii, about center."""
    n = px * ss; u, v = grid(n, half); u = u + center[0]; v = v + center[1]; r2 = u * u + v * v; on = r2 < 1; s = star_dir(phase, tilt); C = camera(lon, lat)
    z = np.sqrt(np.maximum(1 - r2, 0)); N = np.stack([u, v, z], -1)[on]; P = np.ascontiguousarray(N @ C); km = 2 * half * 6371 / n
    c, _ = EL.weather(P, t, seed, px_km=km, trace_grid=trace_grid)
    if not clouds: c = c * 0
    height = EL.surface(P, seed, km); land = height > 0; mu0 = N @ s; mu = N[:, 2]
    top = np.zeros((n, n), np.float32); top[on] = np.where(c[:, 0] > .3, c[:, 1], np.maximum(height, 0)) / 6371
    sh = cast_shadows(top, u, v, s, 2 * half / n, 1.5, 26)[on]
    gy, gx = np.gradient(top * 1., 2 * half / n); slope = np.clip(-(gx[on] * s[0] - gy[on] * s[1]), -.35, .35)     # rows run downward
    lit = np.where(mu0 > 0, np.clip((mu0 + .55 * slope) / np.maximum(mu0, .02), .25, 1.9), 1.) * sh
    img = np.zeros((n, n, len(lams)), np.float32); X = np.log1p(np.array(TAUS) * 4); hi = np.clip((c[:, 1] - 2) / 8, 0, 1)
    tau = np.minimum(c[:, 0], 129); q = np.interp(np.log1p(tau * 4), X, np.arange(len(TAUS))); qc = np.interp(np.log1p(c[:, 2] * 4), X, np.arange(len(TAUS)))
    ice = smooth(np.abs(P[:, 2]) + .06 * np.clip(height, -.5, .8) , .90, .945); dry = np.exp(-((np.abs(P[:, 2]) - .4) / .17)**2); snow = np.clip(np.maximum(ice, smooth(height - 3.6 * (1 - P[:, 2]**2), .3, 1.1)), 0, 1)
    for k, lam in enumerate(lams):
        T = [[cloudy(a, h, lam) for a in TAUS] for h in (False, True)]; E = T[0][0].E; D = [[disc_of(x, s) for x in y] for y in T]
        I = np.stack([[d(N[:, 0], N[:, 1]) for d in y] for y in D]); below = np.stack([[np.add(*x.irradiance(mu0)) / x.E for x in y] for y in T]); up = np.stack([[np.add(*x.irradiance(mu)) / x.E / np.maximum(mu, .02) for x in y] for y in T])
        pick = lambda A, h, q: _pick(A[h], q)
        low = pick(I, 0, q) * (1 - hi) + pick(I, 1, q) * hi; clear = I[0, 0]; cir = pick(I, 1, qc) - I[1, 0]
        rock = np.interp(lam, [.39, .45, .5, .55, .6, .65, .7], [.025, .03, .04, .085, .06, .055, .22]); sand = np.interp(lam, [.39, .5, .6, .7], [.08, .19, .33, .40]); sea = np.interp(lam, [.39, .45, .5, .55, .6, .7], [.052, .046, .03, .014, .004, .001])
        A = np.where(land, rock * (1 - dry) + sand * dry, sea); A = A * (1 - snow) + np.interp(lam, [.39, .7], [.86, .80]) * snow
        Eg = pick(below, 0, q) * (1 - hi) + pick(below, 1, q) * hi; Tu = np.minimum(pick(up, 0, q) * (1 - hi) + pick(up, 1, q) * hi, 1)
        cl = np.clip(tau / 3, 0, 1); body = clear + (low - clear) * lit
        L = body + A / np.pi * Eg * Tu * (1 - (1 - sh) * (1 - cl) * .8) + cir * (.3 + .7 * np.exp(-tau / 12))
        # sun glint: Cox-Munk slopes at 6 m/s, unshadowed clear sea only
        h = s + np.array([0, 0, 1.]); h = h / np.linalg.norm(h); ch = np.clip(N @ h, 1e-3, 1); m2 = .003 + .00512 * 6; pr = np.exp(-(1 - ch**2) / ch**2 / m2) / (np.pi * m2)
        w = s[2] * 0 + (h @ s); F = .02 + .98 * (1 - w)**5; Tdir = np.exp(-(np.interp(mu0, T[0][0].at, T[0][0].tauT[0]) + np.interp(mu, T[0][0].at, T[0][0].tauT[0]) + tau * 1.2 + c[:, 2]))
        L = L + np.where((~land) & (snow < .5) & (mu0 > 0), F * pr / (4 * np.maximum(mu, .06) * ch**4) * Tdir * sh, 0)
        out = np.zeros((n, n), np.float32); out[on] = L; rim = (r2 > .975) & (r2 < (1 + 9e4 / 6.371e6)**2)
        sky = T[0][0]; o = np.stack([u[rim] * 6.371e6, v[rim] * 6.371e6, np.full(rim.sum(), 2e7)], -1); J, _ = sky.radiance(o, np.array([0., 0., -1.]), s); J = (J / sky.E).astype(np.float32)
        b = np.zeros((n, n), np.float32); b[rim] = J; off = rim & ~on; out[off] = b[off]
        inside = rim & on; fresh = clear * 0; full = np.zeros((n, n), np.float32); full[on] = clear; out[inside] += (b - full)[inside]
        img[..., k] = np.maximum(out, 0) * E
    return img.reshape(px, ss, px, ss, -1).mean((1, 3))

def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def _pick(A, q):
    i = np.clip(q.astype(int), 0, A.shape[0] - 2); f = q - i; k = np.arange(A.shape[1]); return A[i, k] * (1 - f) + A[i + 1, k] * f

FLAT = {'jupiter': .0649, 'saturn': .098, 'neptune': .0171, 'uranus': .0229}
def giant_globe(kind='jupiter', px=1100, lon=0., lat=0., phase=20., tilt=8., t=40 * DAY, seed=5, half=1.03, ss=2, lams=LAM, center=(0., 0.), f=None, **kw):
    """Bands, ovals and dyes over zone, belt and spot columns solved separately; the pixel mixes their light by area."""
    n = px * ss; u, v = grid(n, half); u = u + center[0]; v = v + center[1]; C = camera(lon, lat); s = star_dir(phase, tilt); q = 1 / (1 - FLAT[kind]) - 1
    # ray against the flattened globe: scale the polar axis
    pole = C @ np.array([0, 0, 1.]); o = np.stack([u, v, 0 * u], -1); op = o @ pole; dp = pole[2]; sc = 1 / (1 - FLAT[kind])**2 - 1
    a = 1 + sc * dp * dp; b = sc * op * dp; c = u * u + v * v + sc * op * op - 1; disc = b * b - a * c; on = disc > 0; z = (-b + np.sqrt(np.maximum(disc, 0))) / a
    X = np.stack([u, v, z], -1)[on]; N = X + sc * (X @ pole)[:, None] * pole; N /= np.linalg.norm(N, axis=1, keepdims=True); P = np.ascontiguousarray(N @ C)
    if f is None:                                         # trace one parcel per final pixel, read the noise at every sample
        m = px; cu, cv = grid(m, half); cu = cu + center[0]; cv = cv + center[1]; k = np.minimum(1, .997 * (1 - FLAT[kind] * (cv / np.maximum(np.hypot(cu, cv), 1e-9))**2) / np.maximum(np.hypot(cu, cv), 1e-9)); cu, cv = cu * k, cv * k
        co = np.stack([cu, cv, 0 * cu], -1).reshape(-1, 3); op = co @ pole; bb = sc * op * dp; cc = (co**2).sum(1) + sc * op * op - 1; cz = (-bb + np.sqrt(np.maximum(bb * bb - a * cc, 0))) / a; CX = co + np.stack([0 * cz, 0 * cz, cz], -1); CN = CX + sc * (CX @ pole)[:, None] * pole; CN /= np.linalg.norm(CN, axis=1, keepdims=True)
        jj, ii = np.nonzero(on); f = giant.field(kind, lonlat=P, t=t, seed=seed, coarse=(np.ascontiguousarray(CN @ C), (m, m), (jj + .5) / ss - .5, (ii + .5) / ss - .5), **kw)
    mu0 = N @ s; img = np.zeros((n, n, len(lams)), np.float32); la = f['lat0']
    if kind == 'jupiter':
        belt = np.interp(la, giant.BELT[:, 0], giant.BELT[:, 1]); d = belt + .13 * f['s1'] + .10 * f['s2']; hot = smooth(f['s1'] - 1.1 * np.abs(np.degrees(np.arcsin(P[:, 2])) - 7.6) / 1.6, .1, .9)
        d = d * (1 - .85 * f['white']) * (1 - .8 * f['ring']) * (1 - f['spot']) + f['spot'] * (.62 + .1 * f['s2']); names = ('zone', 'belt', 'spot', 'polar'); d = np.clip(d, 0, 1.25); po = smooth(np.abs(P[:, 2]), .72, .93)
        w = {'zone': (1 - d) * (1 - f['spot']), 'belt': d * (1 - f['spot']), 'spot': f['spot'] * d / .62, 'polar': 0 * d}; w['zone'] += f['spot'] * (1 - d / .62)
        w = {k: x * (1 - .7 * po) for k, x in w.items()}; w['polar'] = .7 * po; mk = {k: (lambda k=k: worlds.jupiter(k)) for k in names}
    elif kind == 'saturn':
        from dataclasses import replace
        def sat(red, tau, k):
            w = worlds.saturn(); w.particles[0].tau = tau; w.particles[1].table = worlds.CHROMO(red); return w
        d = .5 + .5 * np.sin(np.radians(la) * 13.) * .8 + .28 * np.sin(np.radians(la) * 95.) * smooth(la, 66, 72) + .10 * f['s1'] + .07 * f['s2']; po = smooth(f['lat'], 66, 80); d = np.clip(d + .5 * po, 0, 1.3)
        w = {'pale': 1 - d, 'tan': d}; mk = {'pale': lambda: sat(.6, 16., 0), 'tan': lambda: sat(1.25, 9., 1)}
        blue = smooth(f['lat'], 75.2, 76.6) * (1 - .8 * smooth(f['lat'], 87.2, 88.6)); w = {k: x * (1 - .7 * blue) for k, x in w.items()}
        def deep():
            w = worlds.saturn(); w.particles[0].tau = 4.; w.particles[1].tau = 1.; return w
        w['deep'] = .7 * blue; mk['deep'] = deep
    else:
        def nep(tau, haze, white):
            w = worlds.neptune(); w.particles[1].tau = tau; w.particles[0].tau = haze
            if white: w.particles.append(worlds.Particles('methane ice', 1.6, worlds.with_gas(.3, .12), (3., .2, 1.3, 0.)))
            return w
        st = smooth(.75 * f['s2'] + .55 * f['s1'], 1.25, 2.3) * (np.exp(-((np.abs(np.degrees(np.arcsin(P[:, 2]))) - 32) / 11)**2)) + .55 * f['ring'] * smooth(f['s2'], -.2, 1.) * (la < -24)
        st = np.clip(st, 0, 1); d = np.clip(.45 + .30 * np.sin(np.radians(la) * 7) + .14 * f['s1'] + .85 * f['spot'], 0, 1.5) * (1 - st)
        w = {'clear': 1 - d - st, 'dark': d, 'white': st}; mk = {'clear': lambda: nep(2.4, .26, 0), 'dark': lambda: nep(.9, .18, 0), 'white': lambda: nep(2., .22, 1)}
    names = [k for k in w if k in mk]
    for k, lam in enumerate(lams):
        L = 0
        for m in names:
            sky = Saved(f'{kind}-{m}', mk[m], lam); L = L + w[m] * disc_of(sky, s)(N[:, 0], N[:, 1]) * sky.E
        img[..., k][on] = np.maximum(L, 0)
    return img.reshape(px, ss, px, ss, -1).mean((1, 3)), f

def warm(what):
    """Fill the cache for one family (run several in parallel)."""
    if what.startswith('earth'):
        h = what.endswith('high'); [cloudy(a, h, l) for a in TAUS for l in LAM]
    else: giant_globe(what, px=16, ss=1)

# ------------------------------------------------------------- photographs
def white_exposure(E, lams=LAM, level=.8):
    """Exposure that puts a white card facing the star at `level`."""
    return level * np.pi / to_xyz(E, lams)[1]
def develop(L, lams=LAM, exposure=None, key=.18, balance=True):
    """Spectral radiance to an sRGB picture: daylight white balance, exposure in 1/(cd m^-2), then a film shoulder on
    luminance that leaves hue alone. Nothing is added to the light."""
    X = to_rgb(L, lams)
    if balance: w = to_rgb(sun_irradiance(lams), lams); X = X * (w @ np.array([.2126, .7152, .0722]) / w)
    Y = np.maximum(X @ np.array([.2126, .7152, .0722]), 1e-30); e = exposure or key / np.percentile(Y[Y > Y.max() * 1e-3], 50); X = X * e; Y = Y * e
    f = lambda y: np.where(y < .6, y, .6 + .4 * (1 - np.exp(-(y - .6) / .4))); X = X * (f(Y) / Y)[..., None]; m = X.max(-1, keepdims=True); g = f(Y)[..., None]
    X = np.where(m > 1, g + (X - g) * np.clip((1 - g) / np.maximum(m - g, 1e-6), 0, 1), X); X = np.clip(X, 0, 1)
    return np.where(X < .0031308, 12.92 * X, 1.055 * np.maximum(X, 1e-9)**(1 / 2.4) - .055)
def develop_rgb(X, exposure):
    """The same film for light already in linear sRGB (night scenes, line light)."""
    X = np.asarray(X, float) * exposure; Y = np.maximum(X @ np.array([.2126, .7152, .0722]), 1e-30); f = lambda y: np.where(y < .5, y, .5 + .5 * (1 - np.exp(-(y - .5) / .5))); X = X * (f(Y) / Y)[..., None]
    # colours outside the screen's range are pulled toward grey, as eye and film do
    lo = np.minimum(X.min(-1, keepdims=True), 0); G = f(Y)[..., None]; X = G + (X - G) * np.clip(G / np.maximum(G - lo, 1e-12), 0, 1); m = X.max(-1, keepdims=True); X = np.where(m > 1, G + (X - G) * np.clip((1 - G) / np.maximum(m - G, 1e-6), 0, 1), X); X = np.clip(X, 0, 1)
    return np.where(X < .0031308, 12.92 * X, 1.055 * np.maximum(X, 1e-9)**(1 / 2.4) - .055)
def save(path, img, quality=93):
    from PIL import Image
    Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1')).save(path, quality=quality)

if __name__ == '__main__': warm(sys.argv[1])
