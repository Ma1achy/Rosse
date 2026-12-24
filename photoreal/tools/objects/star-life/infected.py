"""An infected star: records from the rules (node), the mat, what light is left. Star surfaces, cameras, glare and film are stars-look's, unchanged."""
import ctypes as ct, json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'stars-look'))
import look as LK
import develop as D
from look import Camera, CStar, CCam, arr, fp, f32, unit, CloseStar, Look
OUT = os.environ.get('LIFE_OUT', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)


def build():
    so = os.path.join(HERE, '_life.so'); src = [os.path.join(d, f) for d in (HERE, os.path.join(HERE, '..', 'stars-look')) for f in os.listdir(d) if f.endswith(('.h', '.cpp'))]
    if not os.path.exists(so) or any(os.path.getmtime(s) > os.path.getmtime(so) for s in src): subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', '-o', so + '.tmp', os.path.join(HERE, 'life.cpp')], check=True); os.replace(so + '.tmp', so)
    return ct.CDLL(so)


LIFE = build()


class CMat(ct.Structure): _fields_ = [('cut', f32), ('soft', f32), ('thick', f32), ('stir', f32), ('days', f32), ('h', f32), ('H', f32), ('seed', ct.c_uint32), ('rot', f32)]


def ball(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; a = np.pi * (1 + 5**.5) * i; s = np.sqrt(1 - z * z); return np.stack([s * np.cos(a), s * np.sin(a), z], -1)


class Mat:
    """The mat whose mean cover over the whole star is exactly `cover` (the record's number)."""

    def __init__(self, L, cover, seed=5, days=0., stir=.10, soft=.42, thick=2.6, h=.004, H=.006, rot=0., n=40000):
        self.L, self.cover = L, cover; self.c = CMat(9e9, soft, thick, stir, days, h, H, seed, rot); self.pts = ball(n)
        if cover <= 0: return
        f = self.field(self.pts, .02); lo, hi = f.min() - 3, f.max()
        for _ in range(40): m = (lo + hi) / 2; c = np.mean(1 - np.exp(-self.depth(f, m))); lo, hi = (m, hi) if c > cover else (lo, m)
        self.c.cut = (lo + hi) / 2

    def depth(self, f, cut): s = self.c.soft; k = self.c.thick; x = np.maximum((f - cut) / s, 0); v = np.maximum((f - cut) / s + .9, 0); return k * .55 * x * x / (1 + .55 * x * x) + .055 * k * v * v / (1 + v * v)      # as mat_depth in mat.h

    def field(self, p, foot=.001): a = arr(p); o = np.zeros(len(p), np.float32); LIFE.mat_at(ct.byref(self.L.c), ct.byref(self.c), len(p), a[1], f32(foot), o.ctypes.data_as(fp)); return o

    def view(self, cam):
        o = np.zeros((cam.h, cam.w, 4), np.float32); o[..., 0] = 1
        if self.cover > 0: LIFE.mat_view(ct.byref(self.L.c), ct.byref(self.c), ct.byref(cam.c), o.ctypes.data_as(fp))
        return o


def records(star='SOL', years=(0,), seed=77): return json.loads(subprocess.run(['node', os.path.join(HERE, 'record.ts'), star, str(seed), *map(str, years)], capture_output=True, text=True, check=True).stdout)['at']


def sun(seed=12, frac=.42, t=0.): s = CloseStar(1, 4570, seed=seed); return Look(s, t_hours=(s.cycle * frac + 3) * 24 + t)


class CPatch(ct.Structure): _fields_ = [('c', f32 * 3), ('e', f32 * 3), ('f', f32 * 3), ('half', f32), ('n', ct.c_int), ('tau', fp), ('lo', f32), ('hi', f32), ('seed', ct.c_uint32), ('t', f32)]


class Close:
    """The mat over a square of the star, half-width `half` radii about direction m, for views from close by. lo, hi: heights of the layer, Mm."""

    def __init__(self, M, m, half, n=1400, lo=.5, hi=2.6, t=0., deep=1.):
        self.M = M; m = unit(np.asarray(m, float)); e = unit(np.cross([0, 0, 1.], m)); f = np.cross(m, e); mm = M.L.c.mm; c = self.c = CPatch((f32 * 3)(*m), (f32 * 3)(*e), (f32 * 3)(*f), half, n, None, lo / mm, hi / mm, M.c.seed, t); o = np.zeros((n, n), np.float32); LIFE.mat_patch(ct.byref(M.L.c), ct.byref(M.c), ct.byref(c), o.ctypes.data_as(fp)); self.tau = arr(M.depth(o, M.c.cut) * deep); c.tau = self.tau[1]

    def view(self, cam, steps=96): o = np.zeros((cam.h, cam.w, 4), np.float32); LIFE.mat_near(ct.byref(self.M.L.c), ct.byref(self.c), ct.byref(cam.c), steps, o.ctypes.data_as(fp)); return o
