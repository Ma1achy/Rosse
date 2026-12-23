"""Feeding binaries, second pass: `System` holds one binary, `render` marches it. Kernels in feed2.cpp, the disc's flow in flow.cpp.

Frame turns with the orbit; separation 1; accretor at the origin; donor at (1, 0, 0). Time in 1/(orbital angular speed).
"""
import re
from common import *
import binary as B
from flow import build, Flow, HERE
sys.path.insert(0, os.path.join(HERE, '..', 'stars-look')); sys.path.append(os.path.join(HERE, '..', 'stars-close'))
import look as LK, ctypes as ct
import spots as SPOTS

f32 = ct.c_float; fp = ct.POINTER(f32); arr = LK.arr
NAMES = [n.strip() for n in re.search(r'struct Sys \{.*?float (.*?);', open(os.path.join(HERE, 'gas.h')).read(), re.S).group(1).split(',')]
class CSys(ct.Structure): _fields_ = [(n, f32) for n in NAMES]
class CMaps(ct.Structure): _fields_ = [('flow', ct.c_void_p), ('nf', ct.c_int), ('nu', ct.c_int), ('np', ct.c_int), ('span', f32), ('Tr', fp), ('nr', ct.c_int), ('path', fp), ('npath', ct.c_int), ('near', fp), ('ng', ct.c_int), ('tab', fp), ('nt', ct.c_int), ('lt0', f32), ('lt1', f32),
                                       ('heat', fp), ('hv', ct.c_int), ('hu', ct.c_int), ('star', ct.POINTER(LK.CStar)), ('gal', fp), ('sky', f32), ('seed', ct.c_int), ('star_unit', f32), ('spots', ct.c_void_p), ('skin_map', fp), ('sv', ct.c_int), ('su', ct.c_int)]
class CCam(ct.Structure): _fields_ = [('eye', f32 * 3), ('f', f32 * 3), ('r', f32 * 3), ('u', f32 * 3), ('pix', f32), ('w', ct.c_int), ('h', ct.c_int), ('ss', ct.c_int)]
LIB = build('feed2'); NR = 512; EYE = eye_table(); _FLOW = {}
T_MS = lambda m: float(np.interp(m, [.08, .1, .2, .4, .6, .8, 1., 1.4, 2.5, 6], [2600, 2900, 3250, 3500, 4000, 5000, 5780, 6600, 9500, 18000]))


def flow_maps(seed=1):
    if seed not in _FLOW: _FLOW[seed] = Flow(seed)
    return _FLOW[seed]


class Donor(LK.CloseStar):
    """A tidally spun-up star. The parent generator puts nearly all spots near the poles of so fast a star. Roche tomography of AE Aqr and BV Cen
    shows a high-latitude spot, but also spots at most latitudes and a chain reaching down to the inner point, 18-25 % of the hemisphere in all.
    So: the parent's own groups, thinned; smaller groups from a slower twin at lower latitudes; and a chain on the side that faces the accretor."""

    def __init__(self, *a, chain=7, low=64, **k): super().__init__(*a, **k); slow = dict(k, period_days=9., seed=k["seed"] + 71); _, self.chain, self.low = a, chain, low; self._donor_twin = LK.CloseStar(*a, **slow); self._donor_now = {}

    def at(self, t_days):
        import copy
        if t_days in self._donor_now: return self._donor_now[t_days]
        now = dict(super().at(t_days)); own = sorted(now['pairs'], key=lambda p: -p.q); g = np.random.default_rng([self.seed, 77]); out = []
        def put(p, to, size, uid, turn=0.):
            """Move a group to direction `to`, `size` times as large (flux with the square)."""
            q = copy.copy(p); m = LK.unit(p.plus + p.minus); to = LK.unit(np.asarray(to, float)); e = lambda v: LK.unit(np.cross([0, 0, 1.], v) + 1e-9); A = np.stack([m, e(m), np.cross(m, e(m))]); c, s = np.cos(turn), np.sin(turn); b = e(to); n = np.cross(to, b); Bm = np.stack([to, c * b + s * n, -s * b + c * n]); R = Bm.T @ A
            for k in ('plus', 'minus'):
                v = R @ getattr(p, k); r = np.linalg.norm(v); u = v / r; u = LK.unit(to + (u - to * (u @ to)) * size); setattr(q, k, u * (1 - (1 - r) * size))
            q.q = p.q * size**2; q.area = p.area * size**2; q.uid = uid; out.append(q)
        for i, p in enumerate(own):      # the high-latitude spot seen in the maps is taken as a cluster of ordinary groups, not one sheet
            m = LK.unit(p.plus + p.minus)
            for j in range(2): put(p, m + g.normal(0, .16, 3), .34 * g.lognormal(-.15, .6), int(p.uid) + 100000 * j, g.normal(0, .6))
        src = sorted(self._donor_twin.at(t_days)['pairs'], key=lambda p: -p.q) or own
        for i in range(self.low if src else 0): p = src[i % len(src)]; lat = np.clip(g.normal(0, .55), -1.1, 1.1); lon = g.uniform(-np.pi, np.pi); put(p, [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], np.sqrt(max(p.q, 1e-3)**-1 * 1.15 * g.lognormal(0, 1.4)) , 5000 + i, g.normal(0, .3))
        for i in range(self.chain if src else 0): p = src[(i + 5) % len(src)]; lat = 1.15 * (1 - i / self.chain) + g.normal(0, .06); lon = np.pi + .55 * np.sin(2.2 * lat) + g.normal(0, .12); put(p, [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], np.sqrt(max(p.q, 1e-3)**-1 * 2.2 * g.lognormal(0, .8)), 6000 + i, g.normal(0, .5))
        now['pairs'] = out; self._donor_now[t_days] = now; return now


class System:
    """m1, m2 in solar masses, P in hours, mdot in g/s through the disc, lx in erg/s of central X-rays. Every other number is a field of `Sys`."""

    def __init__(self, m1, m2, p_hr, mdot, lx=0., kind='wd', t2=None, rdisc=1., t=0., albedo=.5, mdot_tr=None, flat=None, seed=1, rin=None, spot=None, star_seed=5, star_age=1500., star_period=None, disc=True, layer=0., **k):
        self.layer = layer; self.a = a = B.separation(m1, m2, p_hr); q = m2 / m1; self.q, self.kind, self.lx, self.seed = q, kind, lx, seed; P = self.P = CSys()
        d = dict(hr=.035, tau=30., tex=.55, heat=.12, shock=.8, bulge=.9, spray=5., warp=0., warp_ph=.6, wind=0., st_w=.0085, st_tau=.9, over=.15, Twd=16000., dtex=1., levels=2, line=.12, mag=0., mag_w=.10, mag_a=.032, mag_T=12500., mag_s=.35, mag_x=0., mag_y=0., mag_z=1., mag_i0=0., mag_i1=1., step_k=1., soft=0., wave=0., skin=0., st_lit=0., fine=0., cover=.13, spot_size=.052, shutter=0., prom=0., bh=1. if kind == 'bh' else 0., gm=float(1 / np.sqrt(1 + q))); d.update(k)
        xl = B.l1(q); rd = rdisc * B.tidal_radius(q); path = B.stream(q, .05 * rd); r = np.hypot(path[:, 0], path[:, 1]); far = np.argmax(np.diff(r) > 0) if (np.diff(r) > 0).any() else len(r); path, r = path[:far], r[:far]; i = np.argmax(r < 1.0 * rd)
        sp = np.hypot(path[:, 2], path[:, 3]); ds = np.hypot(*np.diff(path[:, :2], axis=0).T); tf = np.concatenate([[0], np.cumsum(ds / np.maximum(.5 * (sp[1:] + sp[:-1]), .30))])      # flight time, with a floor on the speed: near the inner point the gas crawls and beads would be squeezed to nothing
        L = np.concatenate([[0], np.cumsum(ds)])
        g = np.linspace(0, L[-1], 420); wid = np.interp(g, L, np.clip(1.1 - .8 * (xl - r) / xl, .45, 1.1) * (1 + .5 * np.exp(-L / .02)))
        self.path = np.stack([np.interp(g, L, path[:, 0]), np.interp(g, L, path[:, 1]), np.interp(g, L, path[:, 2]), np.interp(g, L, path[:, 3]), np.interp(g, L, tf), wid], 1)
        back = np.linspace(.07, .004, 14); pre = np.zeros((14, 6)); pre[:, 0] = self.path[0, 0] + back; pre[:, 1] = self.path[0, 1]; pre[:, 2] = -.15; pre[:, 4] = self.path[0, 4] - back / .30; pre[:, 5] = self.path[0, 5]; self.path = np.concatenate([pre, self.path]); tan = np.gradient(self.path[:, :2], axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]; self.path[:, 2:4] = tan * np.maximum(np.hypot(self.path[:, 2], self.path[:, 3]), .15)[:, None]      # the thread starts under the star's surface, so it has no loose end
        ng = 160; X, Y = np.meshgrid(-.3 + (np.arange(ng) + .5) / ng * 1.3, -.4 + (np.arange(ng) + .5) / ng * .7); D = (X[..., None] - self.path[:, 0])**2 + (Y[..., None] - self.path[:, 1])**2; self.near = np.where(D.min(-1) < ((.05 + .009) if not d['skin'] else 3.6 * d['st_w'] + .009)**2, D.argmin(-1), -1).astype(np.float32); self.ng = ng
        self.r1 = 6.9e8 * (m1 / .8)**-.6 if kind == 'wd' else 1.2e6 if kind == 'ns' else 6 * U.rg(m1); rin = rin or self.r1 / a
        d.update(q=q, t=t, rd=rd, phi_i=np.arctan2(path[i, 1], path[i, 0]), r_i=.97 * rd, rin=rin, xl1=xl, pot0=B.potential(xl, 0, 0, q) - 2e-3, rwd=self.r1 / a if kind == 'wd' else 0, M=U.rg(m1) / a)
        x = np.exp(-np.arange(NR) * 13.8155 / (NR - 1)); rc = x * rd * a; self.r_cm = rc; r0 = max(self.r1, rin * a * .75 if rin * a > 1.5 * self.r1 else 0)
        v = 3 * U.G * U.MSUN * m1 * mdot / (8 * np.pi * rc**3) * np.maximum(1 - np.sqrt(np.minimum(r0 / rc, 1)), .02); irr = lx * (1 - albedo) / (4 * np.pi * rc**2) * d['hr'] * 3.0 * x**.25 * .25
        if flat: v = U.SIGMA * (flat * x**-.35)**4
        d['lit'] = float(np.clip((irr / (v + irr))[0], 0, 1)); k4 = 1 + 6 * d['heat']**2
        if d['mag']: rs = np.hypot(self.path[:, 0], self.path[:, 1]); d['mag_i0'] = float(np.argmax(rs < 1.12 * d['mag'])); d['mag_i1'] = float(np.argmax(rs < .56 * d['mag']) or len(rs) - 2)
        self.Tr = ((v + irr) / U.SIGMA / k4)**.25; self.Tr0 = ((v + irr) / U.SIGMA)**.25
        out = rc >= max(self.r1, rin * a) * .999; self.lit_r = out       # only radii where there is a disc give light
        mt = mdot if mdot_tr is None else mdot_tr; self.spot = U.G * U.MSUN * m1 * mt / (2 * rd * a); ts = spot or np.clip((self.spot / (U.SIGMA * 2 * (.30 * rd * a) * (.10 * rd * a)))**.25, 6500, 22000); d.update(spot_T=ts); d.setdefault('st_T', min(max(.52 * ts, 4300), 9000))
        lv = np.stack([[light(EYE, T)[c] for T in self.Tr] for c in range(3)], 1) * out[:, None]; d.update({'wL%d' % c: float(np.pi * np.trapezoid(lv[::-1, c] * 2 * np.pi * (rc[::-1] / a), rc[::-1] / a)) for c in range(3)})
        self.t2 = d['t2'] = t2 or T_MS(m2); g = [B.gradient(self._lobe_points(xl, d['pot0'], q), q)]; d['grav'] = float(np.linalg.norm(g[0], axis=-1).mean()); self.set(**d); self.m2, self.p_hr = m2, p_hr
        s = (Donor if self.t2 < 6900 else LK.CloseStar)(min(m2, 3.), star_age, period_days=(star_period or p_hr / 24), seed=star_seed, teff=float(self.t2)); self.rs = rs = .5 * (1 - xl) * 1.5; self.look = LK.Look(s, t_hours=0., mm=rs * a / 1e8); self.star = s; self.look.c.tp, self.look.c.tu = .935 * s.t0, .83 * s.t0      # penumbra and umbra of simulated spots on a K2 dwarf, against the quiet surface (arXiv 2412.16921)
        cover, size = d['cover'], d['spot_size']; self.spots = SPOTS.SpotSet(seed=star_seed + d.get('spot_seed', 8), cover=cover, t_star=float(self.t2), companion=(-1, 0, 0), size=size, belts=(10, 50)) if d['skin'] else None; self.skin = None
        self._heat(albedo)

    def _lobe_points(self, xl, p0, q, nv=64):
        c = (np.arange(nv) + .5) / nv * 2 - 1; f = ((np.arange(2 * nv) + .5) / (2 * nv) - .5) * 2 * np.pi; s = np.sqrt(1 - c * c); self.n = n = np.stack(np.broadcast_arrays(s[:, None] * np.cos(f), s[:, None] * np.sin(f), c[:, None]), -1); lo, hi = np.full(n.shape[:2], 1e-3), np.full(n.shape[:2], 1 - xl)
        for _ in range(26): m = (lo + hi) / 2; p = n * m[..., None]; i = (B.potential(p[..., 0] + 1, p[..., 1], p[..., 2], q) < p0) & (p[..., 0] + 1 > xl); lo, hi = np.where(i, m, lo), np.where(i, hi, m)
        self.pts = n * lo[..., None] + np.array([1., 0, 0]); return self.pts

    def set(self, **k):
        for n, v in k.items():
            if n in NAMES: setattr(self.P, n, float(v))

    def _heat(self, albedo):
        """Heat the companion takes from the centre, through the disc's own gas, in K^4 on a latitude-longitude map."""
        from scipy.ndimage import gaussian_filter
        q, a = self.q, self.a; p = self._lobe_points(self.P.xl1, self.P.pot0, q, 128); src = np.array([[x * .10, y * .10, z] for x, y in ((0, 0), (.5, .3), (-.4, .5), (.1, -.6)) for z in np.array([-1.5, -.8, -.3, .3, .8, 1.5]) * self.P.hr], np.float32); s = np.zeros(p.shape[0] * p.shape[1], np.float32); pf = arr(p.reshape(-1, 3))
        LIB.shadow(ct.byref(self.P), len(s), pf[1], len(src), arr(src)[1], s.ctypes.data_as(fp)); s = np.minimum(2 * s.reshape(p.shape[:2]), 1); self.share = s; g = B.gradient(p, q); gn = np.linalg.norm(g, axis=-1); r = np.linalg.norm(p, axis=-1); mu = np.maximum(-(p * g).sum(-1) / r / gn, 0); r_acc = r      # a flat disc shines as the cosine from its axis: little along its own plane; .3 for the hot inner edge
        uv = 2 * np.trapezoid(self.lit_r[::-1] * U.SIGMA * self.Tr0[::-1]**4 * 2 * np.pi * self.r_cm[::-1], self.r_cm[::-1]) * (1 + self.layer) if self.kind == 'wd' else 0.; self.lum = self.lx + uv; self.P.st_lit = (1 - albedo) * (self.lx + .6 * uv) / (4 * np.pi * a * a * U.SIGMA); fx = (1 - albedo) * (self.lx + uv * (2 * np.abs(p[..., 2]) / r_acc + .3)) * mu * s / (4 * np.pi * (r * a)**2)
        # Surface flows carry part of the heat over the edge of the lit side; the reach grows as the lit gas gets hotter than the star (a named guess: a tenth of the radius).
        b = lambda f, k: gaussian_filter(f, k, mode=('nearest', 'wrap')); self.heat = (.80 * b(fx, 2.5) + .14 * b(fx, 8) + .06 * b(fx, 22)) / U.SIGMA

    def _skin(self, nv=1024):
        """The companion's own surface on a latitude-longitude map, made once per system: flux, mottle of the heat it takes, spot share."""
        if self.skin is None or self.skin.shape[0] != nv: r = arr(np.linalg.norm(self._lobe_points(self.P.xl1, self.P.pot0, self.q, 128) - [1., 0, 0], axis=-1)); o = np.zeros((nv, 2 * nv, 3), np.float32); LIB.bake_skin(ct.byref(self.P), ct.byref(self.maps(baked=False)), r[1], 128, 256, nv, 2 * nv, o.ctypes.data_as(fp)); self.skin = o
        return self.skin.ctypes.data_as(fp), nv, 2 * nv

    def maps(self, sky=0., gal=None, tab=None, baked=True):
        skin = self._skin() if baked and self.P.skin > 1 else (None, 0, 0)      # first: it builds maps of its own and would drop the arrays kept below
        f = flow_maps(self.seed); T = np.asarray(EYE if tab is None else tab, np.float32); k = self._keep = [f.maps, arr(self.Tr), arr(self.path), arr(self.near), arr(T), arr(self.heat), arr(GAL if gal is None else gal)]
        return CMaps(k[0].ctypes.data, *f.shape, f.span, k[1][1], NR, k[2][1], len(self.path), k[3][1], self.ng, k[4][1], NT, LT0, LT1, k[5][1], *self.heat.shape, ct.pointer(self.look.c), k[6][1], sky, self.seed, self.look.unit, ct.addressof(self.spots.c) if self.spots else None, *skin)

    def render(self, cam, spp=2, sky=None, gain=0., tab=None, lens=None, star_t=None):
        """Linear light. `gain` is the brightness of a magnitude 0 star per steradian of sky."""
        if star_t is not None: self.look.c.t = star_t
        c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, spp); im = np.zeros((cam.h, cam.w, 3), np.float32); see = np.zeros((cam.h, cam.w), np.float32); n = np.zeros(2); m = self.maps(gain if sky is not None else 0., None if sky is None else sky.gal, tab)
        LIB.render(ct.byref(self.P), ct.byref(m), ct.byref(c), im.ctypes.data_as(fp), see.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); self.steps = tuple(n); im = im.astype(float)
        return im if sky is None else im + sky.project(cam, lens) / cam.pix**2 * see[..., None] * gain

    def eddies(self, lr, ph, t, lev=2):
        q = np.stack([np.ravel(lr), np.ravel(ph)], 1).astype(np.float32); o = np.zeros_like(q); m = self.maps(); LIB.turb_at(ct.byref(self.P), ct.byref(m), len(q), q.ctypes.data_as(fp), ct.c_double(t), lev, o.ctypes.data_as(fp)); return o
