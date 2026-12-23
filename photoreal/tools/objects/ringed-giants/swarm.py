"""Ring pieces anywhere, at any time, with no repeated block: the Python side of swarm/ (Rust, no dependencies; built on first use).

Frame: metres; x outward, y along the longitude, z up; it moves with the orbit at the place asked for. Time in seconds.
EXACT: orbits to first order in distance (Hill's equations), mass kept by the wakes, shadows, star discs. APPROXIMATE: wakes by a sum of swing-amplified
packets instead of a simulation; bumps by a fixed number of push-apart steps; light inside ice by its straight way out. See photoreal/docs/objects/rings-ice.md."""
import os, ctypes as C, hashlib, subprocess, numpy as np
D_ = os.path.dirname(os.path.abspath(__file__)); CACHE = os.environ.get('ROSSE_GIANT_CACHE', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'rosse-giant')); os.makedirs(CACHE, exist_ok=True)
def _build():
    src = [os.path.join(D_, 'swarm', f) for f in ('lib.rs', 'place.rs', 'shape.rs', 'light.rs', 'wide.rs')]; h = hashlib.md5(b''.join(open(f, 'rb').read() for f in src)).hexdigest()[:12]; so = os.path.join(CACHE, f'librings-{h}.so')
    if not os.path.exists(so): subprocess.run(['rustc', '--edition', '2021', '-C', 'opt-level=3', '-C', 'target-cpu=native', '--crate-type', 'cdylib', '-A', 'warnings', src[0], '-o', so + f'.{os.getpid()}'], check=True); os.replace(so + f'.{os.getpid()}', so)
    return C.CDLL(so)
LIB = _build(); P = lambda a, t: a.ctypes.data_as(C.POINTER(t)); dbl, flt = C.c_double, C.c_float
LIB.rings_swarm.restype = C.c_int64; LIB.rings_shape.restype = dbl
BODY = np.dtype([('p', 'f4', 3), ('r', 'f4'), ('q', 'f4', 4), ('id', 'u4'), ('unit', 'u4'), ('cl', 'u4'), ('main', 'u4')])
GM = dict(saturn=3.7931e16, uranus=5.794e15, neptune=6.8365e15, rock=5.2e15, young=3.7931e16); J2 = dict(saturn=.0162907, uranus=.0033437, neptune=.0034084, rock=.0011, young=.0162907)
# rmax: largest piece, m; q: size law; ncl: classes, each half the size of the last; sig, sigz: swing in and through the plane, m (rms); wake: strength; lam: spacing of ropes, m
# pile: share of the smaller pieces stuck to larger ones; spin: turns per orbit of the largest; wear: 0 fresh break .. 1 rounded; frost: grains lying on it; rock: 1 rock; clear: clean ice in fresh faces
# dirt: unevenness; ell: how far light creeps, m; trans: light let through a thin edge
KIND = {
 'A': dict(rmax=5., q=2.9, ncl=5, sig=3.2, sigz=2.6, wake=.70, lam=55., pile=.74, spin=.9, wear=.42, frost=.55, rock=0, clear=.15, dirt=.38, ell=.035, trans=.5),
 'B': dict(rmax=3.5, q=2.9, ncl=5, sig=3.0, sigz=4.2, wake=.38, lam=46., pile=.68, spin=.9, wear=.50, frost=.62, rock=0, clear=.12, dirt=.32, ell=.04, trans=.5),
 'C': dict(rmax=4., q=3.1, ncl=9, sig=2.6, sigz=2.2, wake=0., lam=50., pile=.45, spin=.9, wear=.55, frost=.35, rock=0, clear=.05, dirt=.55, ell=.012, trans=.3),
 'CD': dict(rmax=5., q=2.8, ncl=8, sig=3.0, sigz=2.4, wake=.12, lam=50., pile=.50, spin=.9, wear=.50, frost=.40, rock=0, clear=.06, dirt=.50, ell=.016, trans=.35),
 'uranus': dict(rmax=5., q=2.9, ncl=5, sig=2.6, sigz=3.6, wake=.40, lam=40., pile=.5, spin=.9, wear=.55, frost=.35, rock=0, clear=0., dirt=.10, ell=.002, trans=0.),
 'rock': dict(rmax=4., q=2.9, ncl=6, sig=2.6, sigz=2.4, wake=.55, lam=45., pile=.45, spin=1., wear=.35, frost=.15, rock=1, clear=0., dirt=.16, ell=.001, trans=0.),
 'young': dict(rmax=8., q=2.6, ncl=7, sig=4., sigz=5., wake=.6, lam=70., pile=.35, spin=2.5, wear=.10, frost=.12, rock=0, clear=.75, dirt=.14, ell=.12, trans=.8),
}
FIELDS = 'tau rmax q ncl sig sigz wake lam om kap nu dir pile spin seed eta wear frost rock clear lane push'.split()
def rates(system, r_m, R_m):
    """Orbital rate, and in-plane and vertical swing rates over it, with the planet's bulge."""
    n = np.sqrt(GM[system] / r_m**3); j = J2[system] * (R_m / r_m)**2; return n * (1 + .75 * j), 1 - 1.5 * j, 1 + 1.5 * j
_eta = {}
def eta(k):
    """Mean silhouette of a piece over its ball, by rays, once per kind."""
    if k not in _eta:
        a = pack(KIND[k], 1., 1e-4, 1., 1., 1, 1, .6); g = np.random.default_rng(1); _eta[k] = float(np.mean([LIB.rings_shape(P(a, dbl), C.c_uint32(int(i)), dbl(float(r)), C.c_int64(400)) for i, r in zip(g.integers(1, 2**32 - 1, 300), 10**g.uniform(-1, .6, 300))]))
    return _eta[k]
def pack(k, tau, om, kap, nu, dirn, seed, et): return np.array([dict(k, tau=tau, om=om, kap=kap, nu=nu, dir=dirn, seed=seed, eta=et, lane=2.3, push=0.)[f] if f in ('tau', 'om', 'kap', 'nu', 'dir', 'seed', 'eta', 'lane', 'push') else k[f] for f in FIELDS], float)
def want(eye, heading=(1., 0.), half=np.pi, near=60., pix=6e-4, far=1.2e4, fade=(.25, .8)): return np.array([*eye, *heading, np.cos(min(half, np.pi)) if half < np.pi else -2., near, pix, far, *fade], float)
def pieces(K, W, t=0., steps=112):
    """All pieces wanted at time t, as a record array. Places relative to (eye x, eye y, 0)."""
    n = LIB.rings_swarm(P(K, dbl), P(W, dbl), dbl(t), C.c_int64(steps), None, C.c_int64(0)); o = np.zeros(n, BODY); LIB.rings_swarm(P(K, dbl), P(W, dbl), dbl(t), C.c_int64(steps), o.ctypes.data_as(C.c_void_p), C.c_int64(n)); return o
def crowd(K, x, y, t=0.):
    x = np.ascontiguousarray(x, float); y = np.ascontiguousarray(y, float); o = np.zeros(x.size); LIB.rings_crowd(P(K, dbl), dbl(t), P(x, dbl), P(y, dbl), C.c_int64(x.size), P(o, dbl)); return o.reshape(x.shape)
def quantiles(K, n=24):
    if K[FIELDS.index('wake')] <= 0: return np.ones(1)
    g = np.random.default_rng(3); return np.sort(crowd(K, g.uniform(-3e3, 3e3, 12000), g.uniform(-3e3, 3e3, 12000)))[250::500].copy()      # a copy: Rust reads it as one run of numbers
def render(K, cam, lamps, stuff, w, h, ss, back=None, ring=None, t=0., steps=112, bounces=3, near=70., far=1.2e4, fade=(.25, .8), smooth=2, seed=1, half=None):
    """cam: dict(eye (x, y, z) m, F, R, U in the local frame, fov deg). Returns linear picture, open share, info."""
    F, R, U = cam['F'], cam['R'], cam['U']; tan = np.tan(np.radians(cam['fov']) / 2); hd = np.array(F[:2]) / max(np.hypot(*F[:2]), 1e-9)
    # half angle of the view in the plane, all four corners
    X = np.array([F + a * tan * R + b * tan * h / w * U for a in (-1, 1) for b in (-1, 1)]); el = np.degrees(np.arcsin(X[:, 2] / np.linalg.norm(X, axis=1))); a = np.arccos(np.clip((X[:, :2] @ hd) / np.hypot(X[:, 0], X[:, 1]), -1, 1)).max() if half is None else half; a = np.pi if min(el.min(), 90) < -80 and half is None else min(a + .06, np.pi)
    W = want(cam['eye'], hd, a, near, 2 * tan / w, far, fade); c = np.array([cam['eye'][2], *F, *R, *U, tan, seed, bounces, far, 0.], float); L = np.array([[*l['dir'], l['rad'], *l['rgb'], 0.] for l in lamps], np.float32); s = np.array(stuff, np.float32); b = np.zeros((h, w, 3), np.float32) if back is None else np.ascontiguousarray(back, np.float32); r = np.zeros((h, w, 4), np.float32) if ring is None else np.ascontiguousarray(ring, np.float32); q = quantiles(K); o = np.zeros((h, w, 14), np.float32); info = np.zeros(10)
    LIB.rings_render(P(K, dbl), P(W, dbl), dbl(t), C.c_int64(steps), P(c, dbl), L.ctypes.data_as(C.c_void_p), C.c_int64(len(L)), s.ctypes.data_as(C.c_void_p), C.c_int64(w), C.c_int64(h), C.c_int64(ss), P(b, flt), P(r, flt), P(q, dbl), C.c_int64(q.size), P(o, flt), P(info, dbl))
    if smooth: LIB.rings_smooth(P(o, flt), C.c_int64(w), C.c_int64(h), C.c_int64(smooth))
    return o[..., :3] + o[..., 3:6] * o[..., 6:9], o[..., 13], dict(zip('pieces place_s tree_s rays_s nodes balls skins hits'.split(), info.round(3)))
def stuff(alb, k, tau, planet=(0, 0, 0, 0, 0), lit=(0, 0, 0), dark=(0, 0, 0), gain=1., mode=0., heat=(0,) * 8, inten=.6, night=(0, 0, 0), ell=None):
    a = np.asarray(alb, float); e = k['ell'] * np.array([1., 1 - 1.3 * max(a[0] - a[1], 0), 1 - 1.3 * max(a[0] - a[2], 0)]) if ell is None else ell; return [*a, k['dirt'], *e, k['trans'], *planet, *lit, *dark, gain, mode, *heat, tau, inten, *night]
def look(eye, heading, pitch, fov, roll=0.):
    a, b = np.radians(heading), np.radians(pitch); F = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); u = np.array([0, 0, 1.]) if abs(pitch) < 89 else np.array([1., 0, 0]); R = np.cross(F, u); R /= np.linalg.norm(R); U = np.cross(R, F); c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); return dict(eye=np.array(eye, float), F=F, R=c * R + s * U, U=-s * R + c * U, fov=fov)
def sun_at(lat, lon): a, b = np.radians(lat), np.radians(lon); return np.array([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)])
