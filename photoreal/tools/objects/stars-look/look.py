"""Star records for the compiled kernels, cameras, glare and film. The physics (evolution, spectra, light budget) is stars-close.

Everything is a function of (star, seed, time in hours). Light stays linear until `develop`.
"""
import ctypes as ct, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'stars-close'))
from core import unit, rand, smoothstep, SB, TSUN, DAY
from star import Star as CloseStar, visible, XYZ2RGB
from field import seed_pairs

f32 = ct.c_float; fp = ct.POINTER(f32)
SRC = ['base.h', 'solar.h', 'corona.h', 'look.cpp']


def build():
    """Compile the kernels when a source is newer than the library."""
    src = sorted(f for f in os.listdir(HERE) if f.endswith(('.h', '.cpp'))); count = bool(os.environ.get('LOOK_COUNT')); so = os.path.join(HERE, '_look_count.so' if count else '_look.so')
    if not os.path.exists(so) or any(os.path.getmtime(os.path.join(HERE, s)) > os.path.getmtime(so) for s in src):
        subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', *(['-DCOUNT'] if count else []), '-o', so + '.tmp', os.path.join(HERE, 'look.cpp')], check=True); os.replace(so + '.tmp', so)
    return ct.CDLL(so)


LIB = build()


class CStar(ct.Structure):
    _fields_ = [('np_', ct.c_int), ('px', fp), ('py', fp), ('pz', fp), ('pq', fp), ('m', f32 * 3), ('rss', f32), ('nt', ct.c_int), ('tw', fp), ('seed', ct.c_uint32), ('t', f32), ('mm', f32),
                ('gran', f32), ('gran_rms', f32), ('gran_life', f32), ('super_', f32), ('fib', f32), ('t0', f32), ('tu', f32), ('tp', f32), ('bpeak', f32), ('qnet', f32),
                ('tab', fp), ('nT', ct.c_int), ('nM', ct.c_int), ('x0', f32), ('dx', f32), ('heat', f32), ('tcor', f32), ('spic', f32), ('flare', f32 * 8)]


class CCam(ct.Structure):
    _fields_ = [('eye', f32 * 3), ('f', f32 * 3), ('r', f32 * 3), ('u', f32 * 3), ('pix', f32), ('w', ct.c_int), ('h', ct.c_int), ('ss', ct.c_int)]


class Camera:
    """Position and target in stellar radii; fov is the full width in degrees."""

    def __init__(self, eye, target=(0, 0, 0), fov=30., w=1600, h=1600, up=(0, 0, 1), ss=2):
        self.eye = np.asarray(eye, float); self.f = unit(np.asarray(target, float) - self.eye); self.r = unit(np.cross(self.f, np.asarray(up, float))); self.u = np.cross(self.r, self.f)
        self.w, self.h, self.fov = w, h, fov; self.pix = 2 * np.tan(np.radians(fov) / 2) / w; self.deg = fov / w
        self.c = CCam((f32 * 3)(*self.eye), (f32 * 3)(*self.f), (f32 * 3)(*self.r), (f32 * 3)(*self.u), self.pix, w, h, ss)


def arr(a): a = np.ascontiguousarray(a, np.float32); return a, a.ctypes.data_as(fp)


def groups(star, t_days):
    """Break every tidy pair of the parent generator into a real group: one or two compact leading spots, a trail of
    fragments, pores, and spread plage. Flux of each sign and the total spot flux are the parent's."""
    out = []; tw = []
    for p in star.at(t_days)['pairs']:
        g = np.random.default_rng([star.seed, p.uid]); lead = p.plus if g.random() < .5 else p.minus; trail = p.minus if lead is p.plus else p.plus; sl = 1 if lead is p.plus else -1
        a, b = unit(lead), unit(trail); sep = np.linalg.norm(a - b); mid = unit(a + b); ax = unit(a - b); sd = np.cross(mid, ax); d = 1 - np.linalg.norm(lead); q = p.q
        def put(at, share, peak, sign):
            qq = q * share; dep = np.sqrt(max(qq / peak, 1e-10)); out.append((unit(at) * (1 - max(dep, 2.5e-3)), sign * qq, p))
        big = d > .012; put(a, .56, star_peak(p), sl)
        for k, s in enumerate(g.dirichlet(np.ones(3) * 1.2) * .20): put(a + (ax * g.normal(-.1, .22) + sd * g.normal(0, .24)) * sep, s, 2600, sl)
        for k, s in enumerate(g.dirichlet(np.ones(4)) * .24): put(a + (ax * g.normal(-.15, .33) + sd * g.normal(0, .36)) * sep, s, 420, sl)
        n = 7; sh = np.sort(g.pareto(1.1, n) + .15)[::-1]; sh = sh / sh.sum() * .52
        for k, s in enumerate(sh): put(b + (ax * g.normal(.16, .26) + sd * g.normal(0, .27)) * sep, s, 2700 if k < 5 else 1500, -sl)
        for k, s in enumerate(g.dirichlet(np.ones(6)) * .48): put(b + (ax * g.normal(0, .45) + sd * g.normal(0, .42)) * sep, s, 380, -sl)
        put(mid + (ax * g.normal(.1, .12) + sd * g.normal(0, .3)) * sep, .06, 1700, -sl); put(mid + (ax * g.normal(-.1, .12) + sd * g.normal(0, .3)) * sep, .06, 1700, sl)
        tw.append((*mid, g.choice([-1, 1]) * g.uniform(.5, 1.25), .75 * sep, .35 * sep))
        for k in range(2): tw.append((*unit(mid + (ax * g.normal(0, .5) + sd * g.normal(0, .5)) * sep), g.choice([-1, 1]) * g.uniform(.6, 1.6), .28 * sep, .16 * sep))
    return out, np.array(tw, np.float32).reshape(-1, 6)


def star_peak(p): return p.peak * .95


class Look:
    """One star at one time, ready for the kernels."""

    def __init__(self, star, t_hours=0., mm=None, flare=None, heat=None, **over):
        self.star, self.t = star, t_hours; td = t_hours / 24; now = star.at(td); poles, self.tw = groups(star, td); self.poles = poles
        pos = [p for p, _, _ in poles]; q = [s for _, s, _ in poles]; rss = now['field'].rss
        for p in now['pairs']:                                                     # one image for each sign keeps the source surface nearly exact
            for c, s in ((p.plus, 1), (p.minus, -1)): r = np.linalg.norm(c); tot = s * p.q * 1.06; pos.append(c * rss**2 / r**2); q.append(-tot * rss / r)
        pos = np.array(pos, np.float32).reshape(-1, 3); q = np.array(q, np.float32); self.keep = [arr(pos[:, k]) for k in range(3)] + [arr(q), arr(self.tw.ravel())]; k = self.keep; self.pos, self.q = pos, q
        T = star.table; tab = np.log(np.maximum(np.exp(T.lum)[..., None] * T.chroma, 1e-30)); mu = np.linspace(0, 1, 24); from atmosphere import MU
        tab = np.stack([np.stack([np.interp(mu, MU, tab[i, :, c]) for c in range(3)], -1) for i in range(tab.shape[0])]); tab[..., :] -= np.log(1e6); self.tab = arr(tab); self.unit = 1e6
        mm = mm or star.radius * 695.7; c = CStar(); c.np_ = len(q); c.px, c.py, c.pz, c.pq = (k[i][1] for i in range(4)); c.m = (f32 * 3)(*now['field'].m); c.rss = rss; c.nt = len(self.tw); c.tw = k[4][1]; c.seed = star.seed; c.t = t_hours; c.mm = mm
        c.gran, c.gran_rms, c.gran_life = star.gran, star.gran_rms, star.gran_life * 24; c.super_ = star.super; c.fib = .18 / mm if star.radius < 3 else .16 * star.gran; c.t0 = star.t0 * now['quiet']; c.tu, c.tp, c.bpeak = star.t_umbra, star.t_pen, 3000.
        c.qnet = 14. if star.convective > .5 and star.logg > 2 else 0.; c.tab = self.tab[1]; c.nT, c.nM = tab.shape[:2]; c.x0, c.dx = T.x[0], T.x[1] - T.x[0]; c.heat = star.heat if heat is None else heat; c.tcor = star.t_corona; c.spic = float(np.clip((10**(4.44 - star.logg)) * star.teff / 5772, .05, 50)); c.flare = (f32 * 8)(*(flare or [0] * 8))
        for a, b in over.items(): setattr(c, a, b)
        self.c = c; self.balance(); self.white = self.center()

    def balance(self, n=30000):
        """Set the quiet temperature so that the mean of sigma T^4 over the sphere is the star's luminosity, spots and all."""
        i = np.arange(n) + .5; z = 1 - 2 * i / n; a = np.pi * (1 + 5**.5) * i; s = np.sqrt(1 - z * z); p = np.stack([s * np.cos(a), s * np.sin(a), z], -1)
        for _ in range(2): self.c.t0 *= (self.star.t0**4 / np.mean(self.surface(p, 1e-3)[:, 0].astype(float)**4))**.25

    def center(self): return self.star.table('rgb', np.array([self.star.t0]), np.array([1.]))[0] / self.unit

    def photosphere(self, cam, relief=.35):
        o = np.zeros((cam.h, cam.w, 4), np.float32); LIB.photosphere(ct.byref(self.c), ct.byref(cam.c), f32(relief), o.ctypes.data_as(fp)); return o

    def proms(self, items):
        a = np.array(items, np.float32).reshape(-1, 15); return len(a), arr(a)

    def halpha(self, cam, proms=()):
        n, p = self.proms(proms); o = np.zeros((cam.h, cam.w, 2), np.float32); LIB.halpha(ct.byref(self.c), ct.byref(cam.c), n, p[1], o.ctypes.data_as(fp)); return o

    def bake(self, n=72, nh=36, ng=120, ngh=28, exact=1, near=None, count=12):
        """Connectivity boxes around the largest regions facing `near`, and a coarse one for the whole shell."""
        now = self.star.at(self.t / 24); spec = []
        for p in sorted(now['pairs'], key=lambda p: -p.area):
            m = unit(p.plus + p.minus); s = np.linalg.norm(p.plus - p.minus)
            if near is None or m @ unit(np.asarray(near, float)) > -.25: spec.append([*m, min(1.5 * s, .55), min(1.6 * s, .5)])
        spec = np.array(spec[:count], np.float32).reshape(-1, 5); LIB.bake(ct.byref(self.c), len(spec), arr(spec)[1], n, nh, ng, ngh, exact); self.baked = True

    def euv(self, cam, reach=1.6, fine=10, proms=(), **bake):
        if not getattr(self, 'baked', False): self.bake(near=cam.eye, **bake)
        n, p = self.proms(proms); o = np.zeros((cam.h, cam.w, 6), np.float32); LIB.euv(ct.byref(self.c), ct.byref(cam.c), f32(reach), fine, n, p[1], o.ctypes.data_as(fp)); return o

    def surface(self, n, foot=0., mu=1.):
        a = arr(n); o = np.zeros((len(n), 4), np.float32); LIB.sample_surface(ct.byref(self.c), len(n), a[1], f32(foot), f32(mu), o.ctypes.data_as(fp)); return o


def prom(mid, along, L, H, W, seed, tilt=0., phase=0.):
    mid = unit(np.asarray(mid, float)); ax = np.asarray(along, float); ax = unit(ax - mid * (ax @ mid)); return [*mid, *ax, 0, 0, 0, L, H, W, tilt, seed, phase]


def match_point_light(img, cam, flux):
    """Scale the star's own linear light, band by band, so that its sum over the picture equals the point star's flux (the parent's q)."""
    q = np.asarray(flux, float) / np.maximum(img.reshape(-1, img.shape[-1]).sum(0, dtype=float) * cam.pix**2, 1e-300); return img * q, q
