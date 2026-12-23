"""One place on one planet, ready to be looked at from any height: weather pages around it, clouds and light built from them (Rust), camera and film.

The pages come from planet-giants' stored weather, asked afresh at each block's own cell size. The globe and the inside of the clouds
are therefore the same function of place, drawn by the same march."""
import os, sys, ctypes as ct, hashlib, time
import numpy as np
import model as M
from model import LAM
import flow as FL, giants as G, columns as COL
from light import LUM, film, glare, save, stars
from optics import to_xyz, xyz_to_rgb
from worlds import World as _W0
_H = os.path.dirname(os.path.abspath(__file__)); CACHE = COL.CACHE
_L = ct.CDLL(os.environ.get('ROSSE_DESCENT_LIB', os.path.join(_H, 'target', 'release', 'libgiant_descent.so'))); _p = lambda a: a.ctypes.data_as(ct.c_void_p); vp, sz, fl = ct.c_void_p, ct.c_size_t, ct.c_float
for n, a, r in (('scene_new', [vp, vp, vp, sz, vp, sz, vp, vp, sz, vp, vp], vp), ('scene_free', [vp], None), ('scene_level', [vp, sz, fl, sz, vp, vp, sz, sz, vp], sz), ('scene_light', [vp, sz], fl), ('scene_flash', [vp, sz, vp], fl), ('scene_budget', [vp, vp], None), ('scene_probe', [vp, sz, fl, fl, sz, vp, vp], None), ('scene_render', [vp, sz, sz, vp, vp, vp, vp], None)):
    f = getattr(_L, n); f.argtypes = a; f.restype = r
smooth = G.smooth

# ------------------------------------------------------------------ weather pages
_W = {}
def weather(page):
    if page in G.GIANTS: return G.weather(page)
    if page not in _W:
        import beyond as B, trace as TR; w = B.make(page); _W[page] = (w, TR.Weather(w.flow, w.table, eddies=w.eddies, memory=(2.5, .7) if w.flow.keep > 4 else (1.2, .5), window=w.window))
    return _W[page]
def frame(lon, lat):
    """East, north, up at a place, as rows, in the planet's own axes."""
    U = FL.unit(lon, lat); E = np.array([-U[1], U[0], 0]); E /= np.linalg.norm(E); return np.stack([E, np.cross(U, E), U])
def ground(R, B, n, cell):
    """Unit vectors of a square page's cells: true distance and bearing from its centre."""
    a = (np.arange(n) + .5 - n / 2) * cell; x, y = np.meshgrid(a, a); d = np.hypot(x, y) + 1e-9; q = np.minimum(d / R, np.pi); return (np.cos(q)[..., None] * B[2] + (np.sin(q) / d)[..., None] * (x[..., None] * B[0] + y[..., None] * B[1])).reshape(-1, 3)
def amounts(page, P, cell, u):
    """The one rule from weather to clouds. Columns: decks 0 1 2, storm, dye, lean east, lean north, haze factor."""
    out = np.zeros((len(P), 8), np.float32); W = weather(page); lat = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1)))
    if page in G.GIANTS:
        c, d, h, o, r = G.paint(page, P, W, None, cell) if len(P) > 1500000 else G._paint(page, P, W, None, cell); F = W.F; op = np.asarray(o['open']); n1, n2, n3 = o['n']; ice = page in ('uranus', 'neptune')
        fresh = o['fresh'] if 'fresh' in o else None
        if fresh is None: fresh = np.concatenate([W(P[a:a + 1500000], None, cell)['fresh'] for a in range(0, len(P), 1500000)])
        op = op / .58; top = (.10 + .98 * smooth(c, .10, 1.0)) if not ice else np.clip(1.15 * c**.7, 0, 1.1); calm = np.interp(lat, [q[0] for q in G.GIANTS[page].table], [q[3] for q in G.GIANTS[page].table])
        out[:, 0] = np.clip(top + .9 * np.clip(fresh * 5, 0, .5), 0, 1.15) * (1 - np.clip(op, 0, 1)); out[:, 4] = d if not ice else 0
        out[:, 1] = np.clip(.66 + .17 * n2 - .10 * n1 + .10 * n3, 0, 1.1) * (1 - .93 * np.clip(op, 0, 1)); out[:, 2] = np.clip(.56 + .20 * n1 + .16 * n3 + 1.5 * fresh, 0, 1.15) * (1 - .97 * np.clip(op, 0, 1))
        if ice: out[:, 1] = np.clip(.95 - .10 * d / 5.5 * 4 + .06 * n2, 0, 1.1)
        out[:, 3] = np.clip(6. * fresh + .16 * calm**2 * smooth(n2 + .5 * n3, .3, 1.6), 0, .75) * (1 - np.clip(op, 0, 1)) * (.5 if ice else 1.)
    else:
        w, T = W; F = w.flow; o = [T(P[a:a + 1000000], None, cell, (2., .8, .3) if F.keep > 4 else (.8, .35, .15), max(1., F.R / 6e7 * (4.5 if F.R > 7.5e7 and F.spin < 1e-4 else 1.5 if F.name == 'dwarf' else 1.))) for a in range(0, len(P), 1000000)]; cat = lambda f: np.concatenate([f(q) for q in o]); n1, n2, n3 = (cat(lambda q, i=i: q['n'][i]) for i in range(3)); fresh = cat(lambda q: q['fresh'])
        c = cat(lambda q: q['cloud']) + w.streak * (.6 * n1 + .36 * n2 + .12 * n3) + 1.2 * cat(lambda q: q['turn']) + 2 * fresh; out[:, 0] = np.clip(1.1 * smooth(c, -.1, 1.1), 0, 1.15); out[:, 1] = np.clip(.62 + .18 * n2 - .12 * n1, 0, 1.1); out[:, 2] = np.clip(.56 + .2 * n1 + .16 * n3, 0, 1.1); out[:, 3] = np.clip(6 * fresh + .06 * smooth(n2, .3, 1.6), 0, .9)
    v = np.interp(lat, F.jets[:, 0], F.jets[:, 1]); s = .75 * np.tanh(v / 90.) + .12 * n1; out[:, 5] = np.clip(s, -1.1, 1.1); out[:, 6] = .16 * n2; out[:, 7] = np.clip(1 + .08 * n1, .6, 1.4); return out
def page(world, lon, lat, n, cell, u):
    key = hashlib.sha1(repr((world.page, lon, lat, n, round(cell, 5), open(__file__).read().split('def amounts')[1].split('def page')[0])).encode()).hexdigest()[:14]; f = f'{CACHE}/page-{key}.npy'
    if not os.path.exists(f): R = world.rec.radius / 1e3; P = ground(R, frame(lon, lat), n, cell); np.save(f + '.tmp.npy', np.concatenate([amounts(world.page, P[a:a + 1400000], cell, u) for a in range(0, len(P), 1400000)]).reshape(n, n, 8)); os.replace(f + '.tmp.npy', f)
    p = np.load(f)
    if cell < 9 * u:                              # folds finer than this belong to the volume's own lumps, not to a flat map
        from scipy.ndimage import gaussian_filter; p = gaussian_filter(p, (8. * u / cell, 8. * u / cell, 0), mode='nearest', truncate=3.)
    return p

# ------------------------------------------------------------------ the scene
# cells along a side, cell in length units, layers, light cells along a side, light layers inside the clouds
FULL = ((640, .5, 200, 256, 66), (896, 1.5, 132, 320, 60), (1920, 7., 52, 384, 40), (1600, 40., 40, 400, 34), (1200, 150., 40, 300, 34))
NEAR = ((640, .5, 200, 256, 66), (896, 1.5, 132, 320, 60), (768, 8., 60, 256, 44), (512, 48., 40, 256, 34))
SMALL = ((256, 1.5, 88, 128, 44), (256, 6., 60, 128, 40), (256, 24., 40, 128, 34))
class Scene:
    def __init__(s, world='jupiter', lon=0., lat=0., sun=(40., 120.), blocks=NEAR, rounds=10, seed=11, zdeep=None, verbose=True, pages=None, lift=1.):
        """sun: height above the horizon and bearing from north, degrees, at the site."""
        t = time.time(); w = M.WORLDS[world] if isinstance(world, str) else world; s.w = w; m = s.m = M.Model(w); u = s.u = m.u; s.R = m.R; s.B = frame(lon, lat); s.lat = lat; el, az = np.radians(sun); s.sun = np.array([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)]); s.pole = np.ascontiguousarray(s.B @ np.array([0, 0, 1.]))
        D = m.decks; s.zt = D[0].z + 4.4 * D[0].h; s.zb = D[-1].z - 1.9 * D[-1].h; storm = int(np.argmax([d.warm * min(d.tau, 40.) for d in D])); s.storm = storm
        top = np.interp(np.log(1e-5), np.log(m.p), m.z) if m.p[0] > 1e-5 else m.z[0]; top = float(np.interp(-np.log(2e-5), -np.log(m.p)[::1][np.argsort(-np.log(m.p))], m.z[np.argsort(-np.log(m.p))])); s.top = top; deep = zdeep if zdeep is not None else float(np.interp(np.log(400.), np.log(m.p), m.z)); deep = min(deep, s.zb - 20 * u); s.deep = deep; nr = 1400; dz = (top - deep) / (nr - 1); rows = m.table(deep, dz, nr)
        dk = []; sp = []
        for i, d in enumerate(D):
            vig = float(np.clip(d.warm / 5., .12, 1.)); mx = max(d.sig * 4.2, 11. / u if i == storm else 0.); f = d.g**2; dk.append([d.z, d.h, d.sig, mx, vig, 1.5 if d.T < 200 else 1.]); sp.append(np.concatenate([mx * d.om * (1 - f), mx * (1 - d.om), [d.g / (1 + d.g), 1 / (1 - f)]]))
        while len(sp) < 3: sp.append(np.zeros(18))
        sp.append(np.concatenate([np.full(8, .16 / u * (1 - .81)), np.full(8, 1e-5 / u), [.474, 5.3]])); ring = np.zeros(0, np.float32); rr = np.zeros(2)
        if world == 'saturn': import ringmodel as RM; q = RM.saturn(n=32768); a = q.sheets[0]; s.ringsys = q; ring = np.ascontiguousarray(a.tau, np.float32); rr = np.array([a.r0, a.dr], float)
        h = np.array([u, s.R, storm, seed, m.haze_g, deep, dz, s.zb, s.zt, *s.sun, *s.pole]); E = m.E.astype('f4'); s.Ecol = E; bolt = M.planck(LAM, 14000.); bolt = np.ascontiguousarray(bolt / bolt.mean(), np.float32)
        s.h = _L.scene_new(_p(h), _p(E), _p(bolt), nr, _p(np.ascontiguousarray(rows)), len(D), _p(np.array(dk, np.float32)), _p(np.array(sp, np.float32)), len(ring), _p(rr), _p(ring)); s.blocks = blocks; s.on = []; s.pg = []
        for n, cell, nz, ln, lz in blocks:
            zs = np.linspace(s.zb, s.zt, nz).astype('f4'); zl = np.linspace(s.zb, s.zt, lz); d = zl[1] - zl[0]; a = [s.zt]; b = [s.zb]
            while a[-1] < top: d *= 1.32; a.append(a[-1] + d)
            d = zl[1] - zl[0]
            while b[-1] > deep: d *= 1.32; b.append(b[-1] - d)
            a[-1] = max(top, a[-2] + 1e-2 * u); b[-1] = min(deep, b[-2] - 1e-2 * u); zl = np.concatenate([b[1:][::-1], zl, a[1:]]).astype('f4'); pg = np.ascontiguousarray(page(w, lon, lat, n, cell * u, u) if pages is None else pages(n, cell * u), np.float32); s.pg.append(pg)
            s.on.append(_L.scene_level(s.h, n, cell * u, nz, _p(zs), _p(pg), ln, len(zl), _p(zl)))
        t1 = time.time(); s.left = _L.scene_light(s.h, rounds); s.said = f'{w.rec.name}: blocks {t1 - t:.0f} s, light {time.time() - t1:.0f} s, left over {s.left:.4f}, full 8-cubed blocks {s.on}'; s.nflash = 0
        if verbose: print(s.said, flush=True)
    def __del__(s):
        if getattr(s, 'h', None): _L.scene_free(s.h); s.h = None
    def height(s, bar): return float(np.interp(np.log(bar), np.log(s.m.p), s.m.z))
    def flash(s, x, y, z, joules=2e9, seed=0, size=9.):
        """A branching stroke, crawling mostly level in cloud. joules: light sent out in the frame's 1/24 s."""
        g = np.random.default_rng(seed); P = []
        def walk(p, d, n, w):
            for k in range(n):
                d = d + g.normal(0, .42, 3) * [1, 1, .7]; d /= np.linalg.norm(d); p = p + d * size * s.u / 14; P.append([*p, w])
                if g.random() < .13 and w > .15: walk(p, d + g.normal(0, .8, 3), max(3, int((n - k) * .55)), w * .45)
        walk(np.array([x, y, z], float), np.array([g.normal(), g.normal(), g.normal() * .5]), 18, 1.); P = np.array(P, np.float32); P[:, 3] *= joules * 24 / P[:, 3].sum() / .30 / 1e6 ; r = _L.scene_flash(s.h, len(P), _p(P)); s.nflash += 1; return r             # W per um over 0.3 um, per km2 -> per m2
    def probe(s, l, x, y, z): z = np.ascontiguousarray(z, np.float32); o = np.zeros((len(z), 20), np.float32); _L.scene_probe(s.h, l, x, y, len(z), _p(z), _p(o)); return o
    def budget(s): o = np.zeros(32, np.float32); _L.scene_budget(s.h, _p(o)); return o.reshape(4, 8)
    def raw(s, W, H, x=0., y=0., z=0., yaw=0., pitch=0., fov=60., roll=0., q=1., spp=2, flash=(), seed=0, shadow=True, save=.03, done=.006):
        """Mean of spp passes: light on LAM, sky share, depth, distance, cos to the star. yaw from north to east; fov across."""
        a = np.hypot(x, y) / s.R; k = np.sin(a) / max(np.hypot(x, y), 1e-9); U = np.array([x * k, y * k, np.cos(a)]); eye = U * (s.R + z); E = np.array([1., 0, 0]) - U[0] * U; E /= np.linalg.norm(E); N = np.cross(U, E); ya, pi, ro = np.radians([yaw, pitch, roll]); f = np.cos(pi) * (np.sin(ya) * E + np.cos(ya) * N) + np.sin(pi) * U; r = np.cos(ya) * E - np.sin(ya) * N; up = np.cross(r, f); r, up = np.cos(ro) * r + np.sin(ro) * up, np.cos(ro) * up - np.sin(ro) * r
        s.cam = (eye, r, up, f, np.tan(np.radians(fov) / 2)); amp = np.zeros(16, np.float32); amp[:len(flash)] = flash; A = 0; s.count = np.zeros(8)
        for i in range(spp): o = np.zeros((H, W, 20), np.float32); c = np.zeros(8); cam = np.array([*eye, *r, *up, *f, s.cam[4], q, seed * 131 + i, shadow, save, done, 0, 0], float); _L.scene_render(s.h, W, H, _p(cam), _p(amp), _p(o), _p(c)); A = A + o; s.count += c
        return A / spp
    def dirs(s, W, H):
        eye, r, up, f, tn = s.cam; a = ((np.arange(W) + .5) / W * 2 - 1) * tn; b = (H / W - (np.arange(H) + .5) / W * 2) * tn; d = f + a[None, :, None] * r + b[:, None, None] * up; return d / np.linalg.norm(d, axis=-1, keepdims=True)
    def light(s, A, sky=True, star_seed=3):
        """Linear screen colours in cd/m2: gas and cloud, then what stands behind them: star, rings, stars."""
        H, W = A.shape[:2]; X = rgb(A[..., :8], s.w); T = A[..., 8:16]; d = s.dirs(W, H); px = 2 * s.cam[4] / W; mu = d @ s.sun; th = np.arccos(np.clip(mu, -1, 1)); rs = .00465 * s.w.star[1] / s.w.star[2]; tau = A[..., 16]; tt = T.mean(-1)
        true = np.exp(-tau); q = np.clip(1 - true, 0, 1); disc = np.clip((rs - th) / px + .5, 0, 1); disc *= np.pi * rs**2 / max(disc.sum() * px**2, 1e-30) if disc.sum() > 0 else 0; wd = np.radians(4.) * np.sqrt(1 + np.minimum(tau, 30) * .35); halo = np.exp(-.5 * (th / wd)**2) / (2 * np.pi * wd**2)
        L = T * s.Ecol * (true * disc / (np.pi * rs**2) + q * halo)[..., None]; bg = stars(H, W, px, star_seed)
        if hasattr(s, 'ringsys'): Lr, Tr = s.rings(d); L = L * Tr + T * Lr; bg = bg * Tr.mean(-1, keepdims=True)
        return X + rgb(L, s.w) + bg * tt[..., None]
    def rings(s, d):
        eye = s.cam[0] / s.R; den = d @ s.pole; t = -(eye @ s.pole) / np.where(abs(den) < 1e-6, 1e-6, den); Q = eye + t[..., None] * d; r = np.linalg.norm(Q, axis=-1); a = s.ringsys.sheets[0]; k = (r - a.r0) / a.dr; ok = (t > 0) & (k > 0) & (k < len(a.tau) - 1); i = np.clip(k, 0, len(a.tau) - 1).astype(int); px = 2 * s.cam[4] / d.shape[1]; w = np.clip(t * px / a.dr / np.maximum(abs(den), .03), 1, 4000).astype(int); cum = np.concatenate([[0], np.cumsum(a.tau)]); lo, hi = np.clip(i - w // 2, 0, len(a.tau)), np.clip(i + w // 2 + 1, 1, len(a.tau)); tau = np.where(ok, (cum[hi] - cum[lo]) / np.maximum(hi - lo, 1), 0)
        mu, m0 = np.maximum(abs(den), .01), abs(s.sun @ s.pole); same = (den * (s.sun @ s.pole)) < 0; al = np.arccos(np.clip(-(d @ s.sun), -1, 1)); P = 8 / (3 * np.pi) * (np.sin(al) + (np.pi - al) * np.cos(al)); q = np.concatenate([np.zeros((1, 8)), np.cumsum((a.tau[:, None] + 1e-6) * a.w, 0)]); q1 = np.concatenate([[0], np.cumsum(a.tau + 1e-6)]); wv = (q[hi] - q[lo]) / np.maximum(q1[hi] - q1[lo], 1e-12)[..., None]          # particle brightness, averaged over the pixel like the depth
        ref = m0 / (mu + m0) * (1 - np.exp(-tau * (1 / mu + 1 / m0))); y = tau * (1 / mu - 1 / m0); tra = tau / mu * np.exp(-tau / m0) * np.where(abs(y) < 1e-3, 1 - y / 2, -np.expm1(-y) / np.where(abs(y) < 1e-3, 1, y));          # one scattering through the sheet, finite where both slants agree
        b = Q @ s.sun; lit = ~((b < 0) & (np.linalg.norm(Q - b[..., None] * s.sun, axis=-1) < 1)); L = wv * (np.where(same, ref, tra) * P / 4 / np.pi * lit * ok)[..., None] * s.Ecol; return L, np.exp(-tau / mu)[..., None] * np.ones(8)
    def bar(s, z): return float(np.exp(np.interp(-z, -s.m.z, np.log(s.m.p)))) if s.m.z[0] > s.m.z[-1] else 0.
    def kelvin(s, z): return float(np.interp(-z, -s.m.z, s.m.T))
def rgb(L, w=None):
    """Screen colours, luminance in cd/m2; the camera is balanced to the planet's own star."""
    E = M.star_irradiance(LAM, *(w.star if w and w.star[2] < 1e3 else (5772., 1., 1.))); k = xyz_to_rgb(to_xyz(E, LAM)); return xyz_to_rgb(to_xyz(L, LAM)) * ((k @ LUM) / k)
def meter(X, level=.26, pct=50): Y = np.maximum(X @ LUM, 0); Y = Y[Y > .04 * np.percentile(Y, 98)]; return level / max(float(np.percentile(Y, pct)), 1e-9)
def develop(X, e, sat=.92, scatter=.035, contrast=1.45, grey=.22):
    """Lens glare, exposure, then a film's own slope in the mid tones (contrast) before its shoulder. The slope is the camera's, not the scene's; set 1 for a plain record."""
    X = glare(np.maximum(X, 0), scatter); Y = np.maximum(X @ LUM, 1e-12) * e; return film(X * (np.maximum(Y / grey, 1e-3)**(contrast - 1))[..., None], e, sat=sat)
