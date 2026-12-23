"""A picture from close to the ring plane: scene.py for planet, sky and far ring; pieces.py near by; one light level for both."""
import numpy as np, scene as S, pieces as PC, packing, develop as DV
from globe import xyz, screen, LAM
from scene import norm, View
_S = screen(np.eye(3)[None])[0]; _SI = np.linalg.inv(_S)
rgb = lambda X: np.asarray(X) @ _S                                    # XYZ to linear screen colour and back
toxyz = lambda c: np.asarray(c) @ _SI
FINE = (4, 8., .012, .12, 3.1, .22, 1.3, .125)
# block: seed, size m, smallest and largest piece m, size law, full depth, spread m, cell m. wake: strength. sty: 0 fluffy, 1 rock, 2 clean broken ice.
# dirt: unevenness of the dirt; ell: how far light creeps, m; trans: share of light let through a thin edge; glint: rate against settled frost
KIND = {
 'A': dict(block=(1, 64., .16, 5., 2.9, 2.6, 3.4, 1.), wake=.90, thin=False, sty=0, dirt=.35, ell=.05, trans=.55, glint=1.),
 'B': dict(block=(2, 64., .16, 3., 2.9, 5.8, 5.2, 1.), wake=.45, thin=False, sty=0, dirt=.30, ell=.06, trans=.60, glint=1.),
 'C': dict(block=(3, 64., .12, 3., 3.1, .60, 1.8, 1.), wake=0., thin=True, sty=0, dirt=.45, ell=.015, trans=.30, glint=.3),
 'CD': dict(block=(5, 64., .12, 4., 2.8, .60, 2.2, 1.), wake=0., thin=True, sty=0, dirt=.45, ell=.02, trans=.35, glint=.4),
 'uranus': dict(block=(6, 64., .20, 5., 2.9, 3.2, 3.4, 1.), wake=.5, thin=False, sty=0, dirt=.25, ell=.002, trans=0., glint=.02),
 'rock': dict(block=(7, 64., .14, 4., 2.9, 2.6, 3.0, 1.), wake=.6, thin=False, sty=1, dirt=.35, ell=.001, trans=0., glint=.05),
 'young': dict(block=(8, 64., .14, 6., 2.7, 2.6, 4.0, 1.), wake=.7, thin=True, sty=2, dirt=.12, ell=.16, trans=.8, glint=12.),
}
_T = {}
def tile(a):
    if a not in _T: _T[a] = packing.Tile(*a)
    return _T[a]
def sheet_dir(system, tab, mus, r, dirs, s, tau_only=False):
    """What the sheet sends along each ray direction at radius r (screen colour) and lets through. Averaged over +-1 km."""
    sh = S.unpack(*tab.pack)[0]; o = np.array([S.ring_light(sh, mus, tab.cn, system.power, system.surge, 0, system.par, r, 0., -d[0], -d[1], -d[2], s, 2e3 / (system.R_km * 1e3), 0.) for d in dirs]); return rgb(o[:, 1:]), o[:, 0]
class Place:
    """Everything the tracer needs at one radius: size law, colour, depth table, depth factor, and the light balance."""
    def __init__(p, system, r_m, kind, sun_local, planet=(.5, .43, .30), cheap=False, npos=1500, quiet=False):
        k = KIND[kind]; sh = system.sheets[0]; Rm = system.R_km * 1e3; r = r_m / Rm; p.k, p.s, p.system, p.r = k, sun_local, system, r; p.B, p.F, p.thin, p.cheap = tile(k['block']).pack, tile(FINE).pack, k['thin'], cheap
        i0 = int((r - sh.r0) / sh.dr); q = np.clip(np.arange(i0 - 40, i0 + 41), 0, sh.tau.size - 1); p.R = (np.ascontiguousarray(sh.tau[q]), (sh.r0 + sh.dr * (i0 - 40)) * Rm - r_m, sh.dr * Rm, float(k['wake'])); here = PC.depth_at(0., 0., 1e9, p.R); p.tau = here
        w = sh.w[np.clip(np.arange(i0 - 1, i0 + 3), 0, sh.tau.size - 1)].mean(0); A = np.clip(rgb(xyz(w)), .003, .97); p.colour = A; cn = S.ring_phase(system.power); p.M = np.array([k['sty'], k['dirt'], *A, k['ell'], k['trans'], k['glint'], cn, system.power, .22]); p.G = (float(r_m), Rm, *map(float, sun_local), *map(float, planet))
        g = np.random.default_rng(3).uniform(-4e3, 4e3, (20000, 2)); p.gq = np.sort([PC.wake(a, b, .3, p.R[3]) for a, b in g])[500::1000]
        flat = (np.full(3, here), -1e3, 1e3, p.R[3]); p.flat = flat
        # depth factor: open share seen straight through equals exp(-tau) of the sheet
        full = (p.B[9] + p.F[9] if p.thin else p.B[9]); lo, hi = .3, max(full / here * 1.5, 1.)
        for _ in range(9):
            m = np.sqrt(lo * hi); T = _open(p, m, flat, 6000); lo, hi = (lo, m) if T < np.exp(-here) else (m, hi)
        p.sc = float(np.sqrt(lo * hi)); p.balance(npos)
        if not quiet: print(f'{kind}: depth {here:.3f}, factor {p.sc:.3f}, open share {_open(p, p.sc, flat, 20000):.4f} for {np.exp(-here):.4f}, colour {np.round(A, 3)}, light factor {p.raw.min():.2f}..{p.raw.max():.2f} middle {np.median(p.raw):.3f}', flush=True)
    def dirs(p, nh=7, na=12):
        z = np.maximum(np.linspace(0, 1, nh)**2, .012); z[-1] = .9999; a = np.arange(na) * 2 * np.pi / na; D = np.array([[f * Z if j == 2 else np.sqrt(1 - Z * Z) * (np.cos(b) if j == 0 else np.sin(b)) for j in range(3)] for f in (-1, 1) for Z in z for b in a]); return D
    def balance(p, npos, foot=.05):
        """Mean light of the pieces against the sheet, per direction; the pieces are then scaled to it. `raw` keeps what they gave unaided."""
        D = p.dirs(); q = PC.probe(D, npos, 0., foot, p.s, p.B, p.F, p.thin, p.flat, p.sc, p.M, p.G, 3000., 5, p.cheap); mus = np.geomspace(.01, 1, 14); T = S.RingTab(p.system, max(abs(p.s[2]), 1e-4), mus); L, o = sheet_dir(p.system, T, mus, p.r, D, p.s); Y = np.array([.2126, .7152, .0722]); a, b = L @ Y, q[:, :3] @ Y; g = (a / np.maximum(b, 1e-6)).reshape(2, 7, 12); g[:, -1] = g[:, -1].mean(1, keepdims=True); p.raw = g
        p.K = np.repeat(np.clip(g, .1, 8)[..., None], 3, -1); p.probe_open = q[:, 3], o
from numba import njit, prange
@njit(parallel=True, cache=True, fastmath=True)
def _open_(n, B, F, thin, R, sc, seed):
    out = np.zeros(n); far = np.array([1e9, 0, 0]); d = np.array([.002, .001, -1.]); d /= np.sqrt((d**2).sum())
    for i in prange(n): out[i] = PC.meet(np.array([(S._h(i, 1, seed) - .5) * 3e3, (S._h(i, 2, seed) - .5) * 3e3, 30.]), d, 100., B, F, thin, R, sc, .05, 0., far, 0., 0, 0., -1, np.zeros(4))[5] < 0
    return out.mean()
def _open(p, sc, R, n): return _open_(n, p.B, p.F, p.thin, R, sc, 7)
def shot(system, planet, r_m, kind, lon, alt, heading, pitch, sun, w=1600, h=None, ss=3, fov=60., theta=S.RS / 9.58, flat=.098, H=1e-3, moons=(), roll=0., drift=(0., 0.), near=420., far=2200., clear=1.2, seed=1, gain=(1., 1., 1.), relief=.8, warm=(0., 0., 0.), place=None, cheap=False, stats=False, wet=True):
    """alt: metres over the plane; heading: degrees from outward toward the orbit's way. near, far: metres (at 1600 px and 60 degrees) between which pieces give way to the sheet. Returns XYZ picture, open sky, camera, place."""
    h = h or w * 9 // 16; R = system.R_km * 1e3; c, q = np.cos(np.radians(lon)), np.sin(np.radians(lon)); er, ep = np.array([c, q, 0]), np.array([-q, c, 0]); ez = np.array([0, 0, 1.]); a, b = np.radians(heading), np.radians(pitch); d = np.cos(b) * (np.cos(a) * er + np.sin(a) * ep) + np.sin(b) * ez
    e = ((r_m + drift[0]) * er + alt * ez) / R; v = View(eye=e, look=e + d, fov=fov, sun=norm(sun), theta=theta, w=w, h=h, ss=ss, roll=np.radians(roll), up=ez if abs(pitch) < 89 else er)
    kw = dict(moons=moons, relief=relief, gain=gain, warm=warm); M, TB = planet; sheet, cov = S.render(v, M, TB, system, flat, H, **kw); back, c2 = S.render(v, M, TB, system, flat, H, hide=True, **kw); L = lambda x: np.array([x @ er, x @ ep, x[2]]); F, Rt, U = v.frame(); s = L(norm(sun)); p = place or Place(system, r_m, kind, s, cheap=cheap)
    k = (w / 1600) * np.tan(np.radians(30)) / np.tan(np.radians(fov / 2)); near, far = near * k, far * k; dark = S.planet_shadow(*((r_m * er + 0 * ez) / R), norm(sun), 1 / (1 - flat), theta, H)
    out, soft, col, gd, op, ctr = PC.render(w, h, ss, np.array([drift[0], drift[1], float(alt)]), L(F), L(Rt), L(U), np.tan(np.radians(fov) / 2), s, p.B, p.F, p.thin, p.R, p.sc, p.M, p.G, p.K, p.gq, rgb(sheet).astype(np.float32), rgb(back).astype(np.float32), near, far, clear, S.jitter(ss), seed, cheap)
    if not cheap: soft = PC.smooth(PC.smooth(soft, gd, 2, 1), gd, 2, 3)
    img = out + soft * col; wt = np.clip(1 - op, 0, 1); cv = np.where((ctr[..., 0] > 0), np.minimum(op, 1) * c2, cov); p.ctr = ctr; return toxyz(np.maximum(img, 0)).astype(np.float32), cv, v, p
def dummy():
    """A plain globe, for tests that do not need the planet's weather."""
    return np.zeros((258, 514, 4), np.float32), np.full((15, 4, 5, 64, 160, 3), .4, np.float32)
