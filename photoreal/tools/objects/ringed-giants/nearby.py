"""A picture from close to the ring plane: scene.py for planet, sky and far ring; pieces.py near by; one light level for both."""
import os, glob, hashlib, pickle
_d = os.path.dirname(os.path.abspath(__file__)); _t = max(os.path.getmtime(q) for q in glob.glob(os.path.join(_d, '*.py')))
for _f in glob.glob(os.path.join(_d, '__pycache__', '*.nb?')):        # Numba does not notice changes in functions called from another file
    try:
        if os.path.getmtime(_f) < _t: os.remove(_f)
    except FileNotFoundError: pass                                    # another run was quicker
import numpy as np, scene as S, pieces as PC, packing, develop as DV, structure as ST
from numba import njit, prange
from globe import xyz, screen, LAM
from scene import norm, View
_S = screen(np.eye(3)[None])[0]; _SI = np.linalg.inv(_S)
rgb = lambda X: np.asarray(X) @ _S                                    # XYZ to linear screen colour and back
toxyz = lambda c: np.asarray(c) @ _SI
FINE = (4, 8., .012, .12, 3.1, .22, 1.3, .125)
# block: seed, size m, smallest and largest piece m, size law, full depth, spread m, cell m. wake: strength. sty: 0 fluffy, 1 rock, 2 clean broken ice.
# dirt: unevenness of the dirt; ell: how far light creeps, m; trans: share of light let through a thin edge; glint: rate against settled frost
KIND = {
 'A': dict(block=(1, 64., .16, 5., 2.9, 2.6, 3.4, 1.), wake=.92, thin=False, sty=0, dirt=.35, ell=.05, trans=.55, glint=1.),
 'B': dict(block=(2, 96., .16, 3.5, 2.9, 6.5, 5.6, 1.), top=11., wake=.45, thin=False, sty=0, dirt=.30, ell=.06, trans=.60, glint=1.),
 'C': dict(block=(3, 96., .12, 3., 3.1, 1.5, 2.2, 1.), wake=0., thin=True, sty=0, dirt=.45, ell=.015, trans=.30, glint=.3),
 'CD': dict(block=(5, 96., .12, 4., 2.8, 1.5, 2.6, 1.), wake=0., thin=True, sty=0, dirt=.45, ell=.02, trans=.35, glint=.4),
 'uranus': dict(block=(6, 64., .20, 5., 2.9, 3.2, 3.4, 1.), wake=.5, thin=False, sty=0, dirt=.05, ell=.002, trans=0., glint=.02),
 'rock': dict(block=(7, 64., .14, 4., 2.9, 2.6, 3.0, 1.), wake=.6, thin=False, sty=1, dirt=.11, ell=.001, trans=0., glint=.05),
 'young': dict(block=(8, 64., .14, 6., 2.7, 2.6, 4.0, 1.), wake=.7, thin=True, sty=2, dirt=.10, ell=.16, trans=.8, glint=4.),
}
def _src(): return hashlib.md5(b''.join(open(os.path.join(_d, f), 'rb').read() for f in ('pieces.py', 'packing.py', 'nearby.py', 'ringmodel.py', 'structure.py', 'slab.py'))).hexdigest()
_T = {}
def tile(a):
    if a not in _T: _T[a] = packing.Tile(*a)
    return _T[a]
def depth_map(system, r_m, lon, tau, half=8e3, n=201, t=11.):
    """The sheet's depth round one place, metres outward and along the orbit, with everything scene.py puts in it."""
    return _map(np.ascontiguousarray(system.sheets[0].tau), system.sheets[0].r0, system.sheets[0].dr, system.R_km * 1e3, system.kind, system.par, r_m, np.radians(lon), half, n, t)
@njit(parallel=True, cache=True)
def _map(tau, r0, dr, Rm, kind, par, r_m, lon, half, n, t):
    o = np.zeros((n, n)); h = 2 * half / (n - 1)
    for j in prange(n):
        for i in range(n):
            r = (r_m - half + i * h) / Rm; f = lon + (-half + j * h) / r_m; g = 1.
            if kind == 1: a, b, c, d = ST.form(r * ST.R_S, f, h / 1e3, t); r = a / ST.R_S; g = np.exp(b)
            else: r, g = S.modulate(kind, r, f, h / Rm, par)
            u = min(max((r - r0) / dr, 0.), tau.size - 1.001); q = int(u); u -= q; o[j, i] = g * (tau[q] * (1 - u) + tau[q + 1] * u)
    return o
def sheet_dir(system, tab, mus, r, dirs, s, tau_only=False):
    """What the sheet sends along each ray direction at radius r (screen colour) and lets through. Averaged over +-1 km."""
    sh = S.unpack(*tab.pack)[0]; o = np.array([S.ring_light(sh, mus, tab.cn, system.power, system.surge, 0, system.par, r, 0., -d[0], -d[1], -d[2], s, 2e3 / (system.R_km * 1e3), 0.) for d in dirs]); return rgb(o[:, 1:]), o[:, 0]
class Place:
    """Everything the tracer needs at one radius: size law, colour, depth table, depth factor, and the light balance."""
    def __init__(p, system, r_m, kind, sun_local, planet=(.5, .43, .30), cheap=False, npos=1500, quiet=False, shine=None, lon=40.):
        k = KIND[kind]; sh = system.sheets[0]; Rm = system.R_km * 1e3; r = r_m / Rm; p.k, p.s, p.system, p.r = k, sun_local, system, r; p.B, p.F, p.thin, p.cheap = tile(k['block']).pack, tile(FINE).pack, k['thin'], cheap
        i0 = int((r - sh.r0) / sh.dr); q = np.clip(np.arange(i0 - 40, i0 + 41), 0, sh.tau.size - 1); p.R = (depth_map(system, r_m, lon, sh.tau), -8e3, -8e3, 80., float(k['wake']), float(k.get('top', 0.))); here = float(p.R[0].mean()); p.tau = here
        w = sh.w[np.clip(np.arange(i0 - 1, i0 + 3), 0, sh.tau.size - 1)].mean(0); A = np.clip(rgb(xyz(w)), .003, .97); p.colour = A; cn = S.ring_phase(system.power); p.M = np.array([k['sty'], k['dirt'], *A, k['ell'], k['trans'], k['glint'], cn, system.power, .10, 1.]); p.shine = shine; p.G = (float(r_m), Rm, *map(float, sun_local), *map(float, planet))
        g = np.random.default_rng(3).uniform(-4e3, 4e3, (20000, 2)); p.gq = np.sort([PC.wake(a, b, .3, p.R[4]) for a, b in g])[500::1000]
        flat = (np.full((3, 3), here), -1e3, -1e3, 1e3, p.R[4], p.R[5]); p.flat = flat
        key = hashlib.md5((repr((_src(), kind, r_m, tuple(np.round(sun_local, 9)), cheap, npos, lon, system.name, system.kind, None if shine is None else tuple(np.round(np.ravel(shine), 5))))).encode()).hexdigest()[:16]; fn = os.path.join(os.environ.get('ROSSE_GIANT_CACHE', '/tmp'), f'place-{key}.pkl')
        if os.path.exists(fn): p.__dict__.update(pickle.load(open(fn, 'rb'))); return
        # depth factor: open share seen straight through equals exp(-tau) of the sheet
        full = (p.B[9] + p.F[9] if p.thin else p.B[9]); lo, hi = .3, max(full / here * 1.5, 1.)
        for _ in range(9):
            m = np.sqrt(lo * hi); T = _open(p, m, flat, 6000); lo, hi = (lo, m) if T < np.exp(-here) else (m, hi)
        p.sc = float(np.sqrt(lo * hi)); p.balance(npos); pickle.dump({k: getattr(p, k) for k in ('sc', 'K', 'feet', 'raw', 'fix', 'G', 'probe_open')}, open(fn, 'wb'))
        if not quiet: print(f'{kind}: depth {here:.3f}, factor {p.sc:.3f}, open share {_open(p, p.sc, flat, 20000):.4f} for {np.exp(-here):.4f}, colour {np.round(A, 3)}, light factor {p.raw.min():.2f}..{p.raw.max():.2f} middle {np.median(p.raw):.3f}', flush=True)
    def dirs(p, nh=7, na=16):
        z = np.maximum(np.linspace(0, 1, nh)**2, .012); z[-1] = .9999; a = np.arange(na) * 2 * np.pi / na; D = np.array([[f * Z if j == 2 else np.sqrt(1 - Z * Z) * (np.cos(b) if j == 0 else np.sin(b)) for j in range(3)] for f in (-1, 1) for Z in z for b in a]); return D
    def balance(p, npos):
        """Mean light of the pieces against the sheet, per pixel size and direction; the pieces are then scaled to it. `raw` keeps the factors.
        Sunlight and planet light apart: the planet's strength is one number, set so that the pieces send back what the sheet does."""
        npos = int(npos * min(1 / -np.expm1(-p.tau / .35), 5.)); D = p.dirs(); mus = np.geomspace(.01, 1, 14); T = S.RingTab(p.system, max(abs(p.s[2]), 1e-4), mus); L, o = sheet_dir(p.system, T, mus, p.r, D, p.s); Y = np.array([.2126, .7152, .0722]); G0 = p.G[:5] + (0., 0., 0.); feet = np.array([.01, .08, .4, 1.6, 8.]); g = []; p.feet = np.log(feet)
        for f in feet: q = PC.probe(D, npos, 0., f, p.s, p.B, p.F, p.thin, p.flat, p.sc, p.M, G0, 3000., 5, p.cheap); x = ((L @ Y) / np.maximum(q[:, :3] @ Y, 1e-6)).reshape(2, 7, 16); x[:, -1] = x[:, -1].mean(1, keepdims=True); g.append(x)
        p.raw = np.array(g); p.K = np.repeat(np.clip(p.raw, .1, 6)[..., None], 3, -1); p.probe_open = q[:, 3], o
        # reading between table rows leaves the pieces a few per cent bright: measure that at 48 directions off the rows and take it out
        a = np.arange(48); z = -(.12 + .85 * ((a * .618034) % 1)) * (1 if p.s[2] > 0 else -1); b = 2 * np.pi * ((a * .754878 + .3) % 1); O = np.stack([np.sqrt(1 - z * z) * np.cos(b), np.sqrt(1 - z * z) * np.sin(b), z], 1); L2, _ = sheet_dir(p.system, T, mus, p.r, O, p.s); p.fix = []
        for i, f in enumerate(feet): q = PC.probe(O, npos * 2, 0., f, p.s, p.B, p.F, p.thin, p.flat, p.sc, p.M, G0, 5000., 9, p.cheap)[:, :3] @ Y; k = np.array([PC._gain(p.K[i], d[2], np.arctan2(d[1], d[0]), 1. if p.s[2] > 0 else 0.) for d in O]); c = (L2 @ Y).mean() / (q * k).mean(); p.K[i] *= c; p.fix.append(float(c))
        if p.shine is not None:                                       # [face, rgb] of planet light on the ring here
            M = p.M.copy(); M[11] = 0.; E = 0 if p.s[2] > 0 else 1; k = [(0 if E == 0 else 112) + 32 + i for i in range(48)]; q = PC.probe(D[k], npos * 2, 0., .08, p.s, p.B, p.F, p.thin, p.flat, p.sc, M, p.G, 3000., 6, p.cheap); u = p.K[1].reshape(-1, 3)[k]; want = .45 * p.shine[E] * p.colour * -np.expm1(-2 * p.tau); have = (q[:, :3] * u).mean(0); c = np.clip(want / np.maximum(have, 1e-9), 0, 4); p.planet_factor = c; p.planet_bare = p.G; p.G = p.G[:5] + tuple(float(a * b) for a, b in zip(p.G[5:], c))
@njit(parallel=True, cache=True, fastmath=True)
def _open_(n, B, F, thin, R, sc, seed):
    out = np.zeros(n); far = np.zeros(3); far[0] = 1e9; d = np.zeros(3); d[0] = .002; d[2] = -1.
    for i in prange(n): o = np.zeros(3); o[0] = (S._h(i, 1, seed) - .5) * 3e3; o[1] = (S._h(i, 2, seed) - .5) * 3e3; o[2] = 30.; out[i] = PC.meet(o, d, 100., B, F, thin, R, sc, .05, 0., far, 0., 0, 0., -1, np.zeros(4))[5] < 0
    return out.mean()
def _open(p, sc, R, n): return _open_(n, p.B, p.F, p.thin, R, sc, 7)
def shot(system, planet, r_m, kind, lon, alt, heading, pitch, sun, w=1600, h=None, ss=3, fov=60., theta=S.RS / 9.58, flat=.098, H=1e-3, moons=(), roll=0., drift=(0., 0.), near=3000., far=11000., clear=1.2, seed=1, gain=(1., 1., 1.), relief=.8, warm=(0., 0., 0.), place=None, cheap=False, stats=False, wet=True):
    """alt: metres over the plane; heading: degrees from outward toward the orbit's way. near, far: metres (at 1600 px and 60 degrees) between which pieces give way to the sheet. Returns XYZ picture, open sky, camera, place."""
    h = h or w * 9 // 16; R = system.R_km * 1e3; c, q = np.cos(np.radians(lon)), np.sin(np.radians(lon)); er, ep = np.array([c, q, 0]), np.array([-q, c, 0]); ez = np.array([0, 0, 1.]); a, b = np.radians(heading), np.radians(pitch); d = np.cos(b) * (np.cos(a) * er + np.sin(a) * ep) + np.sin(b) * ez
    e = ((r_m + drift[0]) * er + alt * ez) / R; v = View(eye=e, look=e + d, fov=fov, sun=norm(sun), theta=theta, w=w, h=h, ss=ss, roll=np.radians(roll), up=ez if abs(pitch) < 89 else er)
    kw = dict(moons=moons, relief=relief, gain=gain, warm=warm); M, TB = planet; sheet, cov = S.render(v, M, TB, system, flat, H, **kw); back, c2 = S.render(v, M, TB, system, flat, H, hide=True, **kw); L = lambda x: np.array([x @ er, x @ ep, x[2]]); F, Rt, U = v.frame(); s = L(norm(sun)); p = place
    if p is None:
        _, Ep = list(S._SHINE.values())[-1]; t = system.sheets[0]; on = np.where(t.tau > 1e-3)[0]; r0, r1 = t.r0 + on[0] * t.dr, t.r0 + on[-1] * t.dr; a = (r_m / R - r0) / (r1 - r0) * (Ep.shape[1] - 1); b = np.radians(lon) / (2 * np.pi) * Ep.shape[2]; p = Place(system, r_m, kind, s, cheap=cheap, lon=lon, shine=rgb(np.array([[S.grid2(np.ascontiguousarray(Ep[f, :, :, c]), a, b) for c in range(3)] for f in (0, 1)])))
    k = (w / 1600) * np.tan(np.radians(30)) / np.tan(np.radians(fov / 2)); near, far = near * k, far * k; dark = S.planet_shadow(*((r_m * er + 0 * ez) / R), norm(sun), 1 / (1 - flat), theta, H)
    out, soft, col, gd, op, ctr = PC.render(w, h, ss, np.array([drift[0], drift[1], float(alt)]), L(F), L(Rt), L(U), np.tan(np.radians(fov) / 2), s, p.B, p.F, p.thin, p.R, p.sc, p.M, p.G, p.K, p.feet, p.gq, rgb(sheet).astype(np.float32), rgb(back).astype(np.float32), near, far, clear, S.jitter(ss), seed, cheap)
    if not cheap: soft = PC.smooth(soft, gd, 3, 1)
    img = out + soft * col; wt = np.clip(1 - op, 0, 1); cv = np.where((ctr[..., 0] > 0), np.minimum(op, 1) * c2, cov); p.ctr = ctr; return toxyz(np.maximum(img, 0)).astype(np.float32), cv, v, p
def dummy():
    """A plain globe, for tests that do not need the planet's weather."""
    return np.zeros((258, 514, 4), np.float32), np.full((15, 4, 5, 64, 160, 3), .4, np.float32)
