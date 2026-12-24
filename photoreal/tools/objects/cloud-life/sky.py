"""Skies of cloud-life: a world's record (worlds.ts) made into the numbers giant-descent's march reads, and weather pages laid out by a short list of causes.
Air of any make-up; the giant's own model is used where the record says so. EXACT: gas law, balance of weight, Rayleigh formula. APPROXIMATE: adiabat with a floor, one drop size a deck. OURS: deck depths."""
import os, sys, json, subprocess
import numpy as np
_H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('ROSSE_DESCENT_LIB', os.path.join(_H, 'draw', 'target', 'release', 'libcloud_life.so')); os.environ.setdefault('ROSSE_GIANT_CACHE', '/tmp/rosse-giant'); os.makedirs(os.environ['ROSSE_GIANT_CACHE'], exist_ok=True)
sys.path[:0] = [os.path.join(_H, '..', 'giant-descent')]
import model as M, scene as SC
from model import LAM, Deck, STUFF
from optics import planck, star_irradiance, rayleigh_sigma, refractivity, mie, LOSCHMIDT, KB, RGAS, to_xyz, xyz_to_rgb
from light import LUM, film, glare, save
def node(f, *a, say=''): return json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', os.path.join(_H, f), *map(str, a)], input=say, capture_output=True, text=True, check=True).stdout)
WORLDS = node('worlds.ts'); NR = dict(acid=1.42, H2O=1.33, NH3=1.43, CH4=1.30)
class _Rec:
    def __init__(s, name, g, R): s.name, s.gravity, s.radius = name, g, R * 1e3
class _W:
    def __init__(s, name, q): s.rec = _Rec(name, q['g'], q['R']); s.star = tuple(q['star']); s.page = name
class Air:
    """The same fields as giant-descent's Model, for any gas."""
    def __init__(s, name):
        q = WORLDS['skies'][name]; s.q = q; s.w = _W(name, q); s.rec = s.w.rec; mu = q['mu'] * 1e-3; g = q['g']; s.R = q['R']
        p = np.logspace(np.log10(q['pTop']), np.log10(q['pMax']), 1500); T = np.maximum(q['T0'] * (p / q['p0'])**q['nabla'], q['tMin']); lp = np.log(p); z = np.zeros_like(p)
        for k in range(1, len(p)): z[k] = z[k - 1] - RGAS * .5 * (T[k] + T[k - 1]) / (mu * g) * (lp[k] - lp[k - 1]) / 1e3
        z -= np.interp(np.log(q['decks'][-1]['p']), lp, z); s.zref = q['decks'][-1]['p']; s.p, s.T, s.z = p, T, z; Hd = lambda t: RGAS * t / (mu * g) / 1e3; s.u = float(Hd(np.interp(q['decks'][-1]['p'], p, T)) / 27.)
        n = p * 1e5 / (KB * T); am = n / LOSCHMIDT; s.sca = np.outer(n, rayleigh_sigma(q['mix'], LAM)) * 1e3; s.abs = np.zeros((len(p), 8)); s.xch4 = 0 * p; s.planck = np.stack([planck(l, np.maximum(T, 40.)) for l in LAM], 1); s.nu = refractivity(q['mix'], .56) * am; s.E = star_irradiance(LAM, *q['star'])
        h = q['haze']; a, b = h['p']; prof = am / (1 + (p / a)**6) / (1 + (b / p)**1.5); col = -np.trapezoid(prof, z); m = [mie(l, h['r'], .2, 1.45, k) for l, k in zip(LAM, h['red'] * np.interp(LAM, [.4, .48, .56, .69], [.030, .012, .0045, .0015]))]; q0 = np.interp(.56, LAM, [k[0] for k in m]); s.haze_om = np.array([k[1] for k in m]); s.haze_g = float(np.mean([k[2] for k in m])); s.haze = prof[:, None] / col * h['tau'] * np.array([k[0] for k in m]) / q0
        s.decks = []
        for d in q['decks']:
            Td = float(np.interp(d['p'], p, T)); H = Hd(Td); mm = [mie(l, d['r'], .15, NR[d['stuff']], float(np.interp(l, [.40, .52, .69], d['ink']))) for l in LAM]; s.decks.append(Deck(d['stuff'], d['p'], Td, float(np.interp(np.log(d['p']), lp, z)), d['h'] * H, d['tau'], d['tau'] / (d['h'] * H), np.array([k[1] for k in mm]), float(np.mean([k[2] for k in mm])), d['warm'], 0., d['r']))
        d0 = s.decks[-1]; s.dyez = np.exp(-.5 * ((z - d0.z - .9 * d0.h) / (.8 * d0.h))**2); s.dyez /= -np.trapezoid(s.dyez, z); s.dye = np.array(q['ink']) * 1.2
    at = M.Model.at; table = M.Model.table; say = M.Model.say
def giant(name):
    q = WORLDS['giants'][name]; m = M.Model(M.WORLDS[q['base']]); m.q = q; d = m.decks[-1]; m.dyez = np.exp(-.5 * ((m.z - d.z - 1.1 * d.h) / (.8 * d.h))**2); m.dyez /= -np.trapezoid(m.dyez, m.z); m.dye = np.array(q['ink']) * 1.2; return m

# ------------------------------------------------------------------ weather from a few causes
def _h(i, j, s): n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 15)) * 2246822519) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffffff) / 2147483648. - 1
def noise(x, y, s): i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; q = lambda t: t**3 * (t * (t * 6 - 15) + 10); a, b = q(a), q(b); f = lambda p, r: _h(i + p, j + r, s); return (f(0, 0) * (1 - a) + f(1, 0) * a) * (1 - b) + (f(0, 1) * (1 - a) + f(1, 1) * a) * b
def fbm(x, y, s, n=5): return sum(noise(x * 2.03**k + 17.3 * k, y * 2.03**k - 9.1 * k, s + k) * .55**k for k in range(n))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def weather(causes, u, seed=1):
    """Pages for giant-descent from causes, lengths in the world's own unit u (a twenty-seventh of a scale height).
    cover (amount of decks 0 1 2), patch (size, depth: broken cloud), canyon (x, y, bearing, width, wander, decks), storm (x, y, radius, strength), wave (length, bearing, depth, deck), clear (x, y, radius, decks), bloom (strength, x, y, bearing, width, length), wind (east, north lean), haze."""
    def f(n, cell):
        a = (np.arange(n) + .5 - n / 2) * cell / u; x, y = np.meshgrid(a, a); P = np.zeros((n, n, 8), np.float32); P[..., 7] = 1.; low = 1 / np.maximum(cell / u, 1e-3)
        for c in causes:
            k = c[0]; v = c[1:]
            if k == 'cover':
                for d in range(3): P[..., d] = v[d]
            elif k == 'patch': size, deep, decks = v; g = fbm(x / size, y / size, seed + 5); [P.__setitem__((..., d), np.clip(P[..., d] + deep * g, 0, 1.1)) for d in decks]
            elif k == 'canyon':
                cx, cy, th, wd, wander, decks = v; t = np.radians(th); al = (x - cx) * np.sin(t) + (y - cy) * np.cos(t); ac = (x - cx) * np.cos(t) - (y - cy) * np.sin(t); w = wd * (1 + .35 * noise(al / (3.1 * wd), 0 * al + 3.3, seed + 30)); ac = ac + wander * (fbm(al / (4.5 * wd), 0 * al + .7, seed + 31, 3)) + .35 * wd * fbm(x / (.8 * wd), y / (.8 * wd), seed + 33, 3); g = 1 - np.exp(-(np.abs(ac) / w)**6); [P.__setitem__((..., d), P[..., d] * g) for d in decks]; rim = np.exp(-((np.abs(ac) / w - 1.5) / .45)**2); P[..., decks[-1]] = np.clip(P[..., decks[-1]] + .25 * rim, 0, 1.15)
            elif k == 'storm': cx, cy, r, s = v; P[..., 3] = np.maximum(P[..., 3], s * np.exp(-(np.hypot(x - cx, y - cy) / r)**6))
            elif k == 'storms': P[..., 3] = np.maximum(P[..., 3], v[0])
            elif k == 'clear': cx, cy, r, decks = v; g = 1 - np.exp(-(np.hypot(x - cx, y - cy) / r * (1 + .25 * fbm(x / r * 2, y / r * 2, seed + 40, 3)))**5); [P.__setitem__((..., d), P[..., d] * g) for d in decks]
            elif k == 'wave': L, th, deep, d = v; t = np.radians(th); ph = ((x * np.sin(t) + y * np.cos(t)) / L + .35 * fbm(x / (5 * L), y / (5 * L), seed + 50, 3)) * 2 * np.pi; keep = 1 - S(.2, .5, np.full_like(x, 1 / (low * L))); P[..., d] = np.clip(P[..., d] + deep * keep * (np.sin(ph) + .25 * np.sin(2 * ph + 1)), 0, 1.15)
            elif k == 'bloom': s, cx, cy, th, wd, ln = v; t = np.radians(th); al = ((x - cx) * np.sin(t) + (y - cy) * np.cos(t)) / ln; ac = ((x - cx) * np.cos(t) - (y - cy) * np.sin(t)) / wd; ac = ac + .55 * fbm(al * 2.2, ac * .7, seed + 60, 4); q = np.exp(-ac**2 - al**4); th_ = fbm(al * 5 + .6 * ac, ac * 7, seed + 66, 6); P[..., 4] += s * q * np.clip(.45 + 1.5 * th_, 0.02, 2.2)
            elif k == 'belts': L, deep, off, decks = v; yy = y / L + off + .10 * fbm(x / (2.2 * L), y / (.8 * L), seed + 70, 6) + .05 * fbm(x / (.35 * L), y / (.2 * L), seed + 71, 5); g = np.sin(2 * np.pi * yy) + .45 * np.sin(2 * np.pi * 2.3 * yy + 1.) + .25 * fbm(x / (.5 * L), y / (.06 * L), seed + 72, 5); [P.__setitem__((..., d), np.clip(P[..., d] + deep * g, 0, 1.15)) for d in decks]
            elif k == 'wind': P[..., 5], P[..., 6] = v
            elif k == 'haze': P[..., 7] = v[0]
        return P
    return f
def grid(size=1., wide=True):
    """Blocks for a scene: finest first, cells in u; `size` scales the finest."""
    b = [(512, .5 * size, 160, 192, 72), (640, 2. * size, 96, 224, 56), (640, 8. * size, 56, 224, 40)]; return tuple(b + ([(512, 48. * size, 40, 224, 32)] if wide else []))
SMALL = ((256, 1., 80, 128, 40), (256, 4., 56, 128, 36), (320, 24., 40, 128, 30))
class Sky(SC.Scene):
    def __init__(s, name, causes, sun, blocks=SMALL, seed=11, pseed=1, lat=20., **k):
        m = giant(name) if name in WORLDS['giants'] else Air(name); s.name = name; keep = M.Model; M.Model = lambda w: m
        try: super().__init__(m.w, 0., lat, sun, blocks=blocks, seed=seed, pages=weather(causes, m.u, pseed), zdeep=float(m.z.min()) + 1e-3 if name in WORLDS['skies'] else -380., **k)
        finally: M.Model = keep
        s.film = m.q['film']
    def colour(s, L):
        """Screen colours in cd/m2. The film stands between the eye that takes this star for white and a daylight film."""
        k = xyz_to_rgb(to_xyz(s.m.E, LAM)); d = xyz_to_rgb(to_xyz(star_irradiance(LAM, 5500., 1., 1.), LAM)); w = (d @ LUM) / d * (((k @ LUM) / k) / ((d @ LUM) / d))**(1 - s.film) if s.film else (d @ LUM) / d; X = xyz_to_rgb(to_xyz(L, LAM)) * np.clip(w, .2, 6.); return X
    def light(s, A, sky=True, star_seed=3):
        keep = SC.rgb; SC.rgb = lambda L, w=None: s.colour(L)
        try: return super().light(A, sky, star_seed)
        finally: SC.rgb = keep
    def look(s, W, H, cam, herd=None, spp=2, more=0, q=1., seed=0, flash=(), save=.03):
        """cam: x y z km, yaw pitch fov roll. The whole frame `spp` times, then pixels with life in them (and their neighbours) `more` times again. Returns mean numbers and the share of pixels with life."""
        import ctypes as ct; x, y, z, yaw, pitch, fov = cam[:6]; roll = cam[6] if len(cam) > 6 else 0.
        a = np.hypot(x, y) / s.R; k = np.sin(a) / max(np.hypot(x, y), 1e-9); U = np.array([x * k, y * k, np.cos(a)]); eye = U * (s.R + z); E = np.array([1., 0, 0]) - U[0] * U; E /= np.linalg.norm(E); N = np.cross(U, E); ya, pi, ro = np.radians([yaw, pitch, roll]); f = np.cos(pi) * (np.sin(ya) * E + np.cos(ya) * N) + np.sin(pi) * U; r = np.cos(ya) * E - np.sin(ya) * N; up = np.cross(r, f); r, up = np.cos(ro) * r + np.sin(ro) * up, np.cos(ro) * up - np.sin(ro) * r
        s.cam = (eye, r, up, f, np.tan(np.radians(fov) / 2)); amp = np.zeros(16, np.float32); amp[:len(flash)] = flash; A = np.zeros((H, W, 20)); n = np.zeros((H, W, 1)); s.count = np.zeros(8); h = herd.h if herd is not None else None; on = np.ones((H, W), bool)
        for i in range(spp + more):
            o = np.zeros((H, W, 20), np.float32); c = np.zeros(8)
            if i == spp:
                m = A[..., 19] > 0; on = m.copy(); on[1:] |= m[:-1]; on[:-1] |= m[1:]; on[:, 1:] |= m[:, :-1]; on[:, :-1] |= m[:, 1:]
                if not on.any(): break
            o[..., 19] = np.where(on, 0, -1); C = np.array([*eye, *r, *up, *f, s.cam[4], q, seed * 131 + i, 1, save, .006, 0, 0], float); L = _L(); L.herd_render(s.h, h, W, H, SC._p(C), SC._p(amp), SC._p(o), SC._p(c)); o[..., 19] = np.maximum(o[..., 19], 0); A += o * on[..., None]; n += on[..., None]; s.count += c
        return A / n
def _L():
    L = SC._L
    if not hasattr(L, '_life'):
        import ctypes as ct; v, z, f = ct.c_void_p, ct.c_size_t, ct.c_float
        for nm, a, r in (('herd_render', [v, v, z, z, v, v, v, v], None), ('herd_free', [v], None), ('herd_reach', [v, v, v], f), ('herd_new', [v, z, v, z, v, z, v, v], v), ('shape_new', [v, z, ct.c_uint64, v, z, v, z, v, z, f], v), ('shape_size', [v, v], None), ('shape_seats', [v, ct.c_uint32, z, ct.c_uint64, f, f, v], z)): g = getattr(L, nm); g.argtypes = a; g.restype = r
        L._life = True
    return L
def develop(X, level=.24, pct=50, contrast=1.3, sat=.95, e=None, grey=.2, scatter=.03):
    Y = np.maximum(X @ LUM, 0); e = e or level / max(float(np.percentile(Y[Y > .02 * np.percentile(Y, 99)], pct)), 1e-12); X = glare(np.maximum(X, 0), scatter); Y = np.maximum(X @ LUM, 1e-12) * e; return film(X * (np.maximum(Y / grey, 1e-3)**(contrast - 1))[..., None], e, sat=sat)
