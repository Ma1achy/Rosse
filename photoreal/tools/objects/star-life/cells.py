"""Cells: shapes, crowds, cameras. Lengths in micrometres; a full-grown cell is 10 across."""
import ctypes as ct, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'stars-look')); import develop as D
OUT = os.environ.get('LIFE_OUT', os.path.join(HERE, 'out')); f32 = ct.c_float; fp = ct.POINTER(f32)
so = os.path.join(HERE, '_life_cell.so'); src = [os.path.join(HERE, 'cell.cpp'), os.path.join(HERE, '..', 'stars-look', 'base.h')]
if not os.path.exists(so) or any(os.path.getmtime(s) > os.path.getmtime(so) for s in src): subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', '-o', so, src[0]], check=True)
LIB = ct.CDLL(so)
WHOLE, YOUNG, OLD, BURST, PAIR, HALF, PLATE, EATEN = range(8)
class World(ct.Structure): _fields_ = [('down', f32 * 3), ('star', f32), ('sky', f32 * 3), ('heat', f32), ('line', f32), ('core', f32 * 3), ('sun', f32 * 3), ('sunrad', f32), ('sunI', f32), ('fog', f32), ('seed', ct.c_uint32), ('mode', ct.c_int)]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# hydrogen's three first visible lines at 2.86 : 1 : .47 (PRIOR, thin gas), as linear RGB: the only light the core has
CORE = np.array([1.0, .16, .52])


def world(mode=0, down=(0, 0, -1), star=1., sky=(.00002, .00002, .00003), heat=1., line=1., core=0., sun=(1, 0, 0), sunrad=.0047, sunI=0., seed=3): return World((f32 * 3)(*unit(down)), star, (f32 * 3)(*sky), heat, line, (f32 * 3)(*(CORE * core)), (f32 * 3)(*unit(sun)), sunrad, sunI, 0, seed, mode)
def face(d, roll=0.):
    """Turn that sends the cell's drive face (its +x) toward d."""
    x = unit(d); y = unit(np.cross([0.12, .31, 1.], x)); z = np.cross(x, y); c, s = np.cos(roll), np.sin(roll); return np.stack([x, c * y + s * z, -s * y + c * z])
def body(at, r=5., m=None, kind=0, dim=1.): return [*at, r, *np.asarray(m if m is not None else np.eye(3)).ravel(), kind, dim]
def kinds(*styles, seed=1):
    for i, s in enumerate(styles): LIB.cell_kind(i, s, seed * 131 + i * 17)
def scene(b): a = np.asarray(b, np.float32); LIB.cell_scene(len(a), a.ctypes.data_as(fp))
class Cam:
    def __init__(self, eye, at, fov, w, h, up=(0, 0, 1), lens=0., focus=None): self.eye = np.asarray(eye, float); f = unit(np.asarray(at, float) - eye); r = unit(np.cross(f, up)); u = np.cross(r, f); self.w, self.h, self.deg = w, h, fov / w; self.pix = 2 * np.tan(np.radians(fov) / 2) / w; self.v = np.array([*self.eye, *f, *r, *u, self.pix, lens, focus or np.linalg.norm(np.asarray(at, float) - eye)], np.float32)
def draw(cam, W, spp=32, depth=5): o = np.zeros((cam.h, cam.w, 4), np.float32); LIB.cell_draw(cam.v.ctypes.data_as(fp), cam.w, cam.h, spp, ct.byref(W), depth, o.ctypes.data_as(fp)); return o
