"""Python side of tracer.cpp: meshes, materials, cameras, worlds of light. Lengths in micrometres for cells; any one unit for other scenes."""
import ctypes as ct, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'stars-look')); import develop as D
OUT = os.environ.get('LIFE_OUT', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True); f32 = ct.c_float; fp = ct.POINTER(f32); ip = ct.POINTER(ct.c_int)
so = os.path.join(HERE, '_life_trace.so'); src = [os.path.join(HERE, 'tracer.cpp'), os.path.join(HERE, '..', 'stars-look', 'base.h')]
if not os.path.exists(so) or any(os.path.getmtime(s) > os.path.getmtime(so) for s in src): subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', '-o', so + '.tmp', src[0]], check=True); os.replace(so + '.tmp', so)
LIB = ct.CDLL(so); LEAF, FLESH, SKIN, DROP = range(4)
F = lambda a: (lambda b: (b, b.ctypes.data_as(fp)))(np.ascontiguousarray(a, np.float32))
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class CMat(ct.Structure): _fields_ = [('type', ct.c_int)] + [(k, f32) for k in 'R0 rough vary through ior sig g'.split()] + [('alb', f32 * 3), ('abs', f32 * 3), ('bump', f32), ('bumpk', f32)]
class CWorld(ct.Structure): _fields_ = [('down', f32 * 3), ('star', f32), ('up', f32 * 3), ('low', f32 * 3), ('sun', f32 * 3)] + [(k, f32) for k in 'sunrad sunI halo hg heat line sig'.split()] + [('alb', f32 * 3), ('seed', ct.c_uint32), ('mode', ct.c_int), ('grain', f32)]


def reset(): LIB.reset()
def mat(type=LEAF, R0=.035, rough=.42, vary=.10, through=0., ior=1.36, sig=0., g=.6, alb=(1, 1, 1), abs=(0, 0, 0), bump=0., bumpk=1.): return LIB.add_mat(ct.byref(CMat(type, R0, rough, vary, through, ior, sig, g, (f32 * 3)(*alb), (f32 * 3)(*abs), bump, bumpk)))
def mesh(p, t, w=None, col=None): p = F(p); n = len(p[0]); w = F(np.tile([0, 0, 1, 0], (n, 1)) if w is None else w); c = F(col) if col is not None else (None, None); t = np.ascontiguousarray(t, np.int32); return LIB.add_kind(n, p[1], w[1], c[1], len(t), t.ctypes.data_as(ip))
def world(down=(0, 0, -1), star=0., up=(0, 0, 0), low=(0, 0, 0), sun=(0, 0, 1), sunrad=.01, sunI=0., halo=0., hg=.7, heat=1., line=1., sig=0., alb=(1, 1, 1), seed=3, mode=0, grain=.12): v = lambda a: (f32 * 3)(*a); return CWorld(v(unit(down)), star, v(up), v(low), v(unit(sun)), sunrad, sunI, halo, hg, heat, line, sig, v(alb), seed, mode, grain)
def face(d, roll=0.):
    """Turn that sends a thing's own +x (a cell's drive face) toward d."""
    x = unit(d); y = unit(np.cross([.12, .31, 1.], x)); z = np.cross(x, y); c, s = np.cos(roll), np.sin(roll); return np.stack([x, c * y + s * z, -s * y + c * z])
def put(at, r=1., m=None, kind=0, mat=0): return [*at, r, *np.asarray(np.eye(3) if m is None else m).ravel(), kind, mat]
def scene(b): a = F(b); LIB.place(len(a[0]), a[1])
def glow(g): a = F(g); LIB.glow(len(a[0]) if len(g) else 0, a[1])
class Cam:
    def __init__(self, eye, at, fov, w, h, up=(0, 0, 1), lens=0., focus=None): self.eye = np.asarray(eye, float); f = unit(np.asarray(at, float) - eye); r = unit(np.cross(f, up)); u = np.cross(r, f); self.w, self.h, self.deg = w, h, fov / w; self.pix = 2 * np.tan(np.radians(fov) / 2) / w; self.v = np.array([*self.eye, *f, *r, *u, self.pix, lens, focus or np.linalg.norm(np.asarray(at, float) - eye)], np.float32)
def draw(cam, W, spp=32, depth=5): o = np.zeros((cam.h, cam.w, 4), np.float32); LIB.draw(cam.v.ctypes.data_as(fp), cam.w, cam.h, spp, ct.byref(W), depth, o.ctypes.data_as(fp)); return o
def fbm(p, k=1., seed=0, oct=3, gain=.55): a = F(p); o = np.zeros(len(a[0]), np.float32); LIB.vnoise(len(o), a[1], f32(k), ct.c_uint32(seed), oct, f32(gain), o.ctypes.data_as(fp)); return o


_ico = {}
def ico(level):
    """A ball of even triangles: 20 x 4^level."""
    if level in _ico: return _ico[level]
    if level == 0: g = (1 + 5**.5) / 2; v = unit(np.array([[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]], float)); t = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    else:
        v, t = ico(level - 1); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); k = e[:, 0].astype(np.int64) * len(v) + e[:, 1]; u, iv = np.unique(k, return_inverse=True); m = unit(v[u // len(v)] + v[u % len(v)]); a, b, c = (iv.reshape(3, -1) + len(v)); t = np.concatenate([np.stack(x, 1) for x in ((t[:, 0], a, c), (t[:, 1], b, a), (t[:, 2], c, b), (a, b, c))]); v = np.concatenate([v, m])
    _ico[level] = v, t; return v, t
