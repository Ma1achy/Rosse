"""The planets of planet-giants, made ready for any camera: weather baked once to a longitude-latitude map, and the light of every
air column stored against star and eye angle. Both come straight from giants.paint and columns.sky; nothing is modelled twice.
Light is in units where a white matt surface facing the star is Y = 1, as CIE XYZ (always positive, so safe to blend)."""
import os, sys, hashlib
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'planet-giants'), os.path.join(HERE, '..', 'planet-atmospheres')]
import columns as C, giants as G
from optics import to_xyz, sun_irradiance, xyz_to_rgb
CACHE = C.CACHE; LAM = C.LAM
SUN = sun_irradiance(LAM); _w = to_xyz(SUN, LAM); WY = _w[1]
def xyz(reflect):
    """Reflectance at LAM (last axis) to XYZ under sunlight, white = Y 1."""
    return to_xyz(np.asarray(reflect) * SUN, LAM) / WY
_wr = xyz_to_rgb(_w / WY)
def screen(X): return xyz_to_rgb(X) / _wr                         # white-balanced to the star, as giants.rgb

PHASES = np.array([0., 6, 16, 30, 48, 66, 84, 102, 120, 135, 150, 162, 171, 177, 180]); NU, NV = 160, 64
def light(kind):
    """[phase, cloud depth, dye, v, u, 3]: u runs toward the star, v across it (even), both over the unit disc. Divided by C.soft(mu0)."""
    fn = f'{CACHE}/light2-{kind}.npy'
    if os.path.exists(fn): return np.load(fn)
    u, v = np.meshgrid(np.sin(np.linspace(-np.pi / 2, np.pi / 2, NU)), np.sin(np.linspace(0, np.pi / 2, NV))); r = np.hypot(u, v); k = np.minimum(1, .988 / np.maximum(r, 1e-9)); u, v = u * k, v * k; z = np.sqrt(np.maximum(1 - u * u - v * v, 0)); _, D, Y = C.MAKE[kind]; out = np.empty((len(PHASES), len(D), len(Y), NV, NU, 3), np.float32)
    for i in range(len(D)):
        for j in range(len(Y)):
            S = [C.sky(kind, i, j, l) for l in LAM]
            for a, ph in enumerate(np.radians(PHASES)):
                s = np.array([np.sin(ph), 0., np.cos(ph)]); m = C.soft(u * s[0] + z * s[2]); R = np.stack([np.pi / q.E * q.radiance(np.stack([u * q.r[0], v * q.r[0], np.full(u.shape, 3 * q.r[-1])], -1).reshape(-1, 3), np.array([0., 0., -1.]), s)[0].reshape(u.shape) for q in S], -1); out[a, i, j] = np.minimum(xyz(np.maximum(R, 0)) / m[..., None], 8.)
    np.save(fn, out); return out

def axes(kind, c, d):
    """Cloud and dye to fractional places on the column grid (as giants.shade)."""
    _, D, Y = C.MAKE[kind]; c = np.clip(c, 0, 1); a = np.interp(c * np.log(30.), np.log(np.array(D) / D[0]), np.arange(len(D))) if D[0] > 0 else np.interp(c * D[-1], D, np.arange(len(D))); return a, np.interp(d, Y, np.arange(len(Y)))
class Halfway:
    """trace.Weather asked once on a grid half as fine; the places parcels came from are smooth, so they are read between grid points and the
    noise is then made at full detail there. A quarter of the tracing."""
    def __init__(s, W, ny, t, px_km, scale=1.):
        import trace as T; s.W, s.F, s.t1, s.ny = W, W.F, W.t1, ny; t = W.t1 if t is None else t; n = int(W.window * T.DAY / W.dtf); E = np.array([e for e in W.eddies if W.F.R / e[0] / 1e3 > 1.5 * px_km] or np.zeros((0, 3))).reshape(-1, 3); s.gens = [T.generations(t, l * T.DAY) for l in (6., 2.5, .8)]; s.st = [max(1, min(n, int(round(g[1] / W.dtf)))) for G_ in s.gens for g in G_]; s.stops = np.unique(s.st); s.T = T
        dl = np.pi / ny; la, lo = np.meshgrid(-np.pi / 2 + (np.arange(ny) + .5) * dl, (np.arange(2 * ny) + .5) * dl, indexing='ij'); P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1).reshape(-1, 3)
        d, X = T._trace(np.ascontiguousarray(P), t, n, s.stops, W.psi, W.src, W.t0, W.dtf, W.table, W.dlt, W.F.R, W.dl, W.waves, W.wsrc, E, W.mem, W.F.seed); s.d = _wrap(d.reshape(ny, 2 * ny, -1)); s.X = _wrap(X.reshape(ny, 2 * ny, -1))
    def __call__(s, P, t=None, px_km=80.):
        q = _between(s.d, P); X = _between(s.X, P).reshape(len(P), -1, 3); X = np.ascontiguousarray((X / np.linalg.norm(X, axis=-1, keepdims=True)).astype(np.float32)); o = dict(zip(('cloud', 'dye', 'fresh', 'turn', 'clear', 'now'), q.T)); o['n'] = []; i = 0
        for k, (G_, size) in enumerate(zip(s.gens, (4.5e6, 1.6e6, 5e5))):
            v = 0; oc = int(np.clip(np.log2(size / 1e3 / px_km), 1, 7))
            for g in G_: v = v + g[2] * s.T._noise(X[:, np.searchsorted(s.stops, s.st[i])], s.F.R / size, s.F.seed + 5003 * g[0] + 97 * k, oc, (.62, .55, .5)[k]); i += 1
            o['n'].append(v)
        return o
def _wrap(A): n = A.shape[0]; O = np.empty((n + 2, 2 * n + 2, A.shape[2]), np.float32); O[1:-1, 1:-1] = A; O[0, 1:-1] = np.roll(A[0], n, 0); O[-1, 1:-1] = np.roll(A[-1], n, 0); O[:, 0] = O[:, -2]; O[:, -1] = O[:, 1]; return O
@njit(parallel=True, cache=True)
def _between(A, P):
    ny = A.shape[0] - 2; dl = np.pi / ny; o = np.empty((P.shape[0], A.shape[2]), np.float32)
    for q in prange(P.shape[0]):
        g = (np.arctan2(P[q, 1], P[q, 0]) % (2 * np.pi)) / dl + .5; f = (np.arcsin(min(max(P[q, 2], -1.), 1.)) + np.pi / 2) / dl + .5; I, J = min(int(g), 2 * ny), min(int(f), ny); g -= I; f -= J
        for c in range(A.shape[2]): o[q, c] = (1 - f) * ((1 - g) * A[J, I, c] + g * A[J, I + 1, c]) + f * ((1 - g) * A[J + 1, I, c] + g * A[J + 1, I + 1, c])
    return o
def bake(kind, ny=2048, t=None, touch=None, tag='', direct=False):
    """float32 [ny + 2, 2 ny + 2, 4]: cloud place, dye place, slope east, slope north (rise over run). touch(P, c, d, h, o) may edit the paint."""
    fn = f'{CACHE}/bake1-{kind}-{ny}-{t}{tag}.npy'
    if os.path.exists(fn): return np.load(fn)
    dl = np.pi / ny; la = -np.pi / 2 + (np.arange(ny) + .5) * dl; lo = (np.arange(2 * ny) + .5) * dl; W = G.weather(kind); W = W if direct else Halfway(W, ny // 2, t, W.F.R / 1e3 * dl); H = np.empty((ny, 2 * ny), np.float32); M = np.empty((ny + 2, 2 * ny + 2, 4), np.float32); n = max(1, 1500000 // (2 * ny))
    for a in range(0, ny, n):
        b = la[a:a + n]; P = np.stack([np.cos(b)[:, None] * np.cos(lo), np.cos(b)[:, None] * np.sin(lo), np.repeat(np.sin(b)[:, None], 2 * ny, 1)], -1).reshape(-1, 3); c, d, h, o, r = G.paint(kind, np.ascontiguousarray(P), W, t, W.F.R / 1e3 * dl)
        if touch: c, d, h = touch(P, c, d, h, o)
        q, e = axes(kind, c, d); s = (len(b), 2 * ny); M[a + 1:a + 1 + len(b), 1:-1, 0] = q.reshape(s); M[a + 1:a + 1 + len(b), 1:-1, 1] = e.reshape(s); H[a:a + n] = h.reshape(s)
    km = W.F.R / 1e3; ge = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * dl * km * np.maximum(np.cos(la), .03)[:, None]); gn = np.gradient(H, dl * km, axis=0); M[1:-1, 1:-1, 2] = ge; M[1:-1, 1:-1, 3] = gn
    M[0, 1:-1] = np.roll(M[1, 1:-1], ny, 0); M[-1, 1:-1] = np.roll(M[-2, 1:-1], ny, 0); M[:, 0] = M[:, -2]; M[:, -1] = M[:, 1]; np.save(fn, M); return M
def half(M):
    """Next coarser map."""
    A = M[1:-1, 1:-1]; A = .25 * (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]); n = A.shape[0]; O = np.empty((n + 2, 2 * n + 2, 4), np.float32); O[1:-1, 1:-1] = A; O[0, 1:-1] = np.roll(A[0], n, 0); O[-1, 1:-1] = np.roll(A[-1], n, 0); O[:, 0] = O[:, -2]; O[:, -1] = O[:, 1]; return O
