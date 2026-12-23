"""Named views. python scenes.py OUT [scale] name...  scale 1 is the full size; smaller is a quick look."""
import os, sys, time
import numpy as np
from look import *
import develop as D
import threads as TH
import chromo as CH
from spots import SpotSet, CSpots

RED = np.array([1., .20, .030])                                                   # one line has no colour range; printed in the usual orange of H-alpha pictures (false colour)


GOLD = np.array([1., .34, .07]) / (np.array([1., .34, .07]) @ D.LUM)                 # one narrow continuum band, printed gold as observatories do (false colour)
mono = lambda L, p: ((p[..., :3] / L.white * D.LUM).sum(-1) * (L.white @ D.LUM))[..., None] * GOLD


def proms(star, n=9, seed=0):
    """Filaments and prominences: along the lines between the old, spread-out fields of either sign, mostly at middle latitudes."""
    g = np.random.default_rng([star.seed, seed]); out = []
    for i in range(n):
        lat = np.radians(g.choice([-1, 1]) * g.uniform(18, 62)); lon = g.uniform(0, 2 * np.pi); m = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]); e = np.array([-np.sin(lon), np.cos(lon), 0]); nn = np.cross(m, e)
        a = g.normal(0, .35) - np.sign(lat) * .3; out.append(prom(m, e * np.cos(a) + nn * np.sin(a), g.uniform(.12, .5), g.uniform(.045, .11), g.uniform(.006, .011), g.integers(1, 9999), g.normal(0, .25)))
    return out


def sun(t=0., seed=3, frac=.35, **k):
    s = CloseStar(1, 4570, seed=seed); return Look(s, t_hours=(s.cycle * frac + 3) * 24 + t, **k)


def region(L, k=0, facing=None):
    q = [p for p in L.star.at(L.t / 24)['pairs']]; q.sort(key=lambda p: -p.area); p = q[k]; m = unit(p.plus + p.minus); a = unit(p.plus - p.minus); return m, unit(a - m * (a @ m)), np.linalg.norm(p.plus - p.minus)


def limb_view(m, ax, dist, up_off=.0, fov=8., w=1600, h=1000, side=0., ss=2, aim=.03):
    """Look along the surface so that point m stands on the horizon, turned by `side` round the vertical at m."""
    b = np.cross(m, ax); t = np.cos(side) * b + np.sin(side) * ax; eye = m * (1 + up_off) + t * dist; return Camera(eye, m * (1 + aim), fov, w, h, up=m, ss=ss)


def over_view(m, ax, height, fov, w, h, tilt=0., turn=0., ss=2):
    b = np.cross(m, ax); c = np.cos(turn) * ax + np.sin(turn) * b; s = np.cross(m, c); eye = m * (1 + height * np.cos(tilt)) - s * height * np.sin(tilt); return Camera(eye, m, fov, w, h, up=s + m * 1e-3, ss=ss)


def composite(e, ha=None, on=None):
    """Observatory-style false colour from linear band light: 30.4 nm and H-alpha red-orange, 17.1 gold, 19.3 green-bronze, 21.1 violet, 9.4 blue-white.
    One fixed gain per band, no local contrast filter."""
    C = np.array([[1., .20, .05], [1., .62, .08], [.30, .85, .52], [.50, .22, 1.], [.20, .70, 1.]]); G = np.array([3.0, 34., 11., 11., 30.]); o = (e[..., :5] * G) @ C
    if ha is not None: o = o * .75 + ha[..., :1] * np.array([1., .10, .03]) * 2.6
    return o


def v_sun_eye(z): L = sun(); c = Camera(unit(np.array([1, .2, .12])) * 7, fov=26, w=int(1800 * z), h=int(1800 * z), ss=2); return D.develop(L.photosphere(c)[..., :3], 4.5, L.white.max(), c.deg, 1.7, wb=light(6300)), 'the Sun by eye'
def v_sun_ha(z):
    L = sun(); c = Camera(unit(np.array([1, .2, .12])) * 7, fov=20, w=int(1800 * z), h=int(1800 * z), ss=2); return D.develop(L.halpha(c, proms(L.star, 14, 2))[..., :1] * RED, 2.9, .17, c.deg, 1.3, 1.45), 'H-alpha'
def v_sun_multi(z):
    L = sun(); c = Camera(unit(np.array([1, .2, .12])) * 7, fov=21, w=int(1800 * z), h=int(1800 * z), ss=2 if z > .5 else 1); P = proms(L.star, 14, 2); e = L.euv(c); h = L.halpha(c, P); return D.develop(composite(e, h), 2.6, .8, c.deg), 'composite'
def whole_sun(z, t=0., w=1600, seed=12, frac=.42, view=(1, .2, .12)):
    """The whole Sun at 17.1 nm: quiet corona with channels, filaments, holes and bright points on the surface; every region with its own bundles, fans and links as threads."""
    L = sun(t, seed, frac=frac); c = Camera(unit(np.array(view, float)) * 7, fov=22, w=int(w * z), h=int(w * z), ss=1 if DIV > 2 else 2); L.bake(near=c.eye, n=40, nh=24, ng=80, ngh=24); near = unit(c.eye); LIB.haze(f32(.05)); LIB.away(1); e = sum(split(c, lambda q: L.euv(q, fine=2))); LIB.haze(f32(1.)); LIB.away(0); th = 0
    P = [p for p in L.star.at(L.t / 24)['pairs'] if unit(p.plus + p.minus) @ near > -.35]; P.sort(key=lambda p: -p.area)
    for i, p in enumerate([p for p in P if np.linalg.norm(p.plus - p.minus) > .022][:14]): m = unit(p.plus + p.minus); s = np.linalg.norm(p.plus - p.minus); a = unit(p.plus - p.minus); a = unit(a - m * (a @ m)); th = th + TH.draw(c, TH.bundles(L, m, a, s, n=int(np.clip(1500 * s, 18, 170)), seed=i, storm=.55)) + TH.draw(c, TH.fans(L, m, a, s, seed=i))
    return L, c, e + th + TH.draw(c, TH.links(L, P))
def v_sun_corona(z): L, c, e = whole_sun(z); x = e[..., 1:2] * G171; return D.develop(x, 1.75, D.meter(x, .03), c.deg, .8, 1.1), 'the Sun, 17.1 nm'
def v_spot(z):
    L = sun(); m, ax, s = region(L); c = over_view(m, ax, .35, np.degrees(2 * np.arctan(.85 * s / .35)), int(1800 * z), int(1200 * z), tilt=.35); return D.develop(mono(L, L.photosphere(c)), 1.4, L.white.max(), c.deg * .5, 1., 1.9, fill=True), 'spots'
def v_spot_ha(z):
    L = sun(); m, ax, s = region(L); c = over_view(m, ax, .35, np.degrees(2 * np.arctan(1.3 * s / .35)), int(1800 * z), int(1200 * z), tilt=.35); return D.develop(L.halpha(c)[..., :1] * RED, 2.6, .17, c.deg * .5, 1.2, 1.4, fill=True), 'spots H-alpha'
def cool_view(L, c, sheets=(), fib=1., grass=True):
    """H-alpha with all cool gas as curves: soft floor, fibrils, spicules, then the hanging sheets from back to front."""
    LIB.blades(0); LIB.hair(0); b = (half(c, lambda q: L.halpha(q), 1) if DIV > 2 else L.halpha(c))[..., :1]; LIB.blades(1); LIB.hair(1); on = TH.limb_share(c)
    if fib: b = TH.over(b, TH.draw(c, CH.fibrils(L, c)))
    if grass: b = TH.over(b, TH.draw(c, TH.spicules(L, c)), on)
    for v in sheets:
        for q in CH.layers(v, c): b = TH.over(b, TH.draw(c, q))
    return b
def limb_ha(z, t=0., w=1600, h=980):
    """A quiescent prominence standing on the horizon behind a small active region: plage, spots, a filament and fibrils in front."""
    L = sun(t, 12, frac=.42); q, a, s = region(L, 3); e = unit(np.cross([0, 0, 1], q)); b = np.cross(q, e); T = lambda d, k=0: unit(np.cos(np.radians(d)) * q - np.sin(np.radians(d)) * b + np.radians(k) * e)      # b points to the camera; T(d) lies d degrees behind the region
    m = T(6.5, 1.5); c = Camera(m * 1.17 + unit(b - m * (b @ m)) * .8, m * 1.026, 17, int(w * z), int(h * z), up=m, ss=2); p = T(17.5, 1.5); f = T(6.5, 6.0)
    return L, c, [CH.prominence(L, p, e * .97 + b * .22, 150, 52, seed=3), CH.prominence(L, f, e * .75 - b * .65, 75, 9, 1.8, 2500, 40, seed=8, depth=2.6)]
def v_limb_ha(z): L, c, P = limb_ha(z); return D.develop(cool_view(L, c, P) * RED, 2.45, .17, c.deg * .5, .9, 1.4), 'prominence'
def ha(L, c, P=()):
    """H-alpha with the spicules laid over it as threads."""
    LIB.blades(0); h = L.halpha(c, P); LIB.blades(1); return TH.over(h[..., :1], TH.draw(c, TH.spicules(L, c)), TH.limb_share(c))
def v_grass(z):
    L = sun(); m = unit(np.array([1, -.6, .62])); ax = unit(np.cross([0, 0, 1], m)); c = limb_view(m, ax, .45, .004, 9., int(1800 * z), int(1000 * z), aim=.0035, ss=1); return D.develop(cool_view(L, c) * RED, 2.8, .17, c.deg * .5, contrast=1.1), 'spicules'
def v_granules(z, t=0.):
    L = sun(t); q = unit(np.array([.35, -1, .08])); c = over_view(q, unit(np.cross([0, 0, 1], q)), .06, 26, int(1800 * z), int(1200 * z), tilt=.95); return D.develop(mono(L, L.photosphere(c, .16)), .9, L.white.max(), c.deg * .6, 1., 2.7, fill=True), 'granules'
HALF = 900          # wider pictures march the smooth gas at half width and height; threads always get every pixel


DIV = 2             # 4 in the fast setting


def split(c, march, ss=2, fine=True):
    """Gas on the coarse grid, the star's own surface at every pixel."""
    LIB.part(1); g = half(c, march, ss); LIB.part(2); k = c if fine else Camera(c.eye, c.eye + c.f, c.fov, c.w, c.h, up=c.u, ss=1); s = march(k); LIB.part(0); return g, s


def half(c, march, ss=2):
    """March on a coarser grid (half size, a quarter in the fast setting) and enlarge smoothly. The star's own edge is never made here."""
    d = DIV; q = Camera(c.eye, c.eye + c.f, c.fov, -(-c.w // d), -(-c.h // d), up=c.u, ss=ss if d == 2 else 1); q.pix = q.c.pix = c.pix * d; e = march(q); o = e
    for ax, n in ((0, c.h), (1, c.w)): x = np.clip((np.arange(n) + .5) / d - .5 + (e.shape[ax] - n / d) / 2, 0, e.shape[ax] - 1.001); i = x.astype(int); w = (x - i).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1)).astype(np.float32); o = np.take(o, i, ax) * (1 - w) + np.take(o, i + 1, ax) * w
    return o


def fast_mode(on=True, q=.4, size=1024):
    """The setting meant for the real frame: tiles and maps for all patterns, coarse march, fewer threads where they are thinner than a pixel."""
    global DIV, HALF; LIB.fast(3 if on else 0, size); LIB.quality(f32(q if on else 1.)); TH.SHARE = .35 if on else 1.; DIV = 4 if on else 2; HALF = 0 if on else 900


def corona(L, c, m, ax, s, n=130, others=2, haze=.05, fine=2, flare=False, far=.9, share=3, **k):
    """Marched smooth gas plus thread bundles of the chosen region and its neighbours."""
    LIB.haze(f32(haze)); hold = L.c.flare[5]; L.c.flare[5] = hold * 0.; e = sum(split(c, lambda q: L.euv(q, fine=fine), fine=False)); L.c.flare[5] = hold; LIB.haze(f32(1)); V = [TH.bundles(L, m, ax, s, n=n, **k)]; near = [p for p in L.star.at(L.t / 24)['pairs'] if .02 < np.linalg.norm(unit(p.plus + p.minus) - m) < far]; near.sort(key=lambda p: -p.area)
    for i, p in enumerate(near[:others]): a = unit(p.plus + p.minus); b = unit(p.plus - p.minus); V.append(TH.bundles(L, a, unit(b - a * (a @ b)), np.linalg.norm(p.plus - p.minus), n=n // share, seed=i + 1))
    if flare: V.append(TH.arcade(L))
    for v in V: e = e + TH.draw(c, v)
    return e


G171 = np.array([1., .62, .16])                                                    # 17.1 nm printed gold, as the observatories do (false colour)
def loops(z, t=0.):
    L = sun(t); m, ax, s = region(L); L.bake(n=48, nh=28, near=m, count=2, ng=40, ngh=16); c = limb_view(m, ax, 1.2, .0, np.degrees(2 * np.arctan(1.6 * s / 1.2)), int(1800 * z), int(1200 * z), side=.5, aim=.4 * s, ss=2 if z > .5 else 1); return corona(L, c, m, ax, s), c
def v_loops(z): e, c = loops(z); x = e[..., 1:2] * G171; return D.develop(x, 2.2, D.meter(x, .05), c.deg * .5), 'loops, 17.1 nm'
def v_loops_bands(z): e, c = loops(z); x = composite(e); return D.develop(x, 2.2, D.meter(x, .05), c.deg * .5), 'loops, five bands'

# ---- stars that are mostly gas -----------------------------------------------------------------------------------------------
class Giant(ct.Structure): _fields_ = [(k, f32) for k in 'T H cell contrast lump env rin dust life t'.split()] + [('seed', ct.c_uint32), ('mol', f32)]
class Roche(ct.Structure): _fields_ = [(k, f32) for k in 'o2 q a xc lev lim'.split()]
class Wind(ct.Structure): _fields_ = [(k, f32) for k in 'T tau_e line uv clump spiral rmax spin t beta wr disc'.split()] + [('R', Roche), ('dark', f32), ('seed', ct.c_uint32)]
class Shell(ct.Structure): _fields_ = [(k, f32) for k in 'T rin rout tau pitch t bipolar'.split()] + [('seed', ct.c_uint32)]
class Pair2(ct.Structure): _fields_ = [('R', Roche)] + [(k, f32) for k in 'T1 g1 T2 r2 rd Hd taud mdot t alb'.split()] + [('ns', ct.c_int), ('path', fp), ('seed', ct.c_uint32), ('spots', ct.c_void_p)]
class Ball(ct.Structure): _fields_ = [(k, f32) for k in 'T cell rms life t dark'.split()] + [('hazy', ct.c_int), ('spots', ct.c_void_p), ('nhot', ct.c_int), ('hot', fp)] + [(k, f32) for k in 'rin rout tdust taudisc'.split()] + [('seed', ct.c_uint32)]
class Rope(ct.Structure): _fields_ = [('n', ct.c_int), ('p', fp), ('twist', f32), ('mass', f32), ('front', f32), ('core', f32), ('seed', ct.c_uint32), ('dir', f32 * 3)]

from core import planck_nu
from star import CIE, FINE
_nu = 2.99792458e14 / FINE
BB = np.array([np.maximum(visible(lambda u, T=T: planck_nu(2.99792458e14 / u, T)), 0) / 1e6 for T in np.exp(np.linspace(np.log(500), np.log(200000), 256))])
_y = BB @ D.LUM; BB = np.maximum(BB, _y[:, None] * .004 + 1e-30)                  # colours outside the screen's range are pulled just inside it
TAB = arr(np.log(BB))
light = lambda T: np.exp(np.array([np.interp(np.log(T), np.linspace(np.log(500), np.log(200000), 256), np.log(BB[:, c])) for c in range(3)]))


def cool_table(logg=0.):
    """Brightness from the parent's molecular atmospheres; hue of a cooler black body. Betelgeuse's magnitudes
    (B 2.27, V 0.42, R -1.17, from memory) give 2950 K from B/V and 2840 K from V/R at a surface of 3600 K, so the factor there is 0.80. The parent's own molecular curves leak too much blue here, a fault its document lists."""
    from atmosphere import atmosphere
    ts = np.geomspace(2000, 5200, 14); c = np.array([visible(lambda u, a=atmosphere(round(float(t), 0), logg): a.flux_at(u) / np.pi) for t in ts]) / 1e6; y = c @ D.LUM; c = np.array([light(t * np.interp(t, [2600, 3600, 4800], [.80, .80, 1.])) for t in ts]); c *= (y / (c @ D.LUM))[:, None]; T = np.exp(np.linspace(np.log(500), np.log(200000), 256)); o = np.log(BB).copy()
    k = (T > 2000) & (T < 5200); m = np.stack([np.interp(np.log(T), np.log(ts), np.log(c[:, i])) for i in range(3)], -1); o[T <= 2000] += m[k][0] - o[k][0]; o[k] = m[k]; return o


COOL = arr(cool_table())
cool = lambda T: np.exp(np.array([np.interp(np.log(T), np.linspace(np.log(500), np.log(200000), 256), COOL[0][:, c]) for c in range(3)]))


def run(fn, st, cam, n, tab=None): o = np.zeros((cam.h, cam.w, n), np.float32); getattr(LIB, fn)(ct.byref(st), (tab or TAB)[1], ct.byref(cam.c), o.ctypes.data_as(fp)); return o


HAL = np.array([1., .10, .22])                                                     # hydrogen glow as the eye sees it: H-alpha with some H-beta and H-gamma


def sky(cam, seed=4, level=1., band=None):
    """A star field with the real counts' slope, light per pixel in arbitrary units; stars are points and get their look from the glare."""
    g = np.random.default_rng(seed); n = int(26000 * (cam.w * cam.h * cam.deg**2) / 900); n = min(max(n, 1500), 60000); X, Y = g.uniform(0, cam.w, n), g.uniform(0, cam.h, n); F = np.minimum(g.random(n)**-.95 * .0022, 3.) * level * (cam.w / 1600)**2; T = np.exp(g.normal(np.log(6200), .32, n)); o = np.zeros((cam.h, cam.w, 3)); C = np.array([light(min(max(t, 3000), 25000)) for t in T]); C /= (C @ D.LUM)[:, None]
    s = .55 * cam.w / 1600 + .15
    for a in range(-1, 3):
        for b in range(-1, 3): ix, iy = np.floor(X - .5).astype(int) + a, np.floor(Y - .5).astype(int) + b; ok = (ix >= 0) & (iy >= 0) & (ix < cam.w) & (iy < cam.h); w = np.exp(-((ix + .5 - X)**2 + (iy + .5 - Y)**2) / (2 * s * s)) / (2 * np.pi * s * s); np.add.at(o, (iy[ok], ix[ok]), (F * w)[ok, None] * C[ok])
    return o


def v_giant(z):
    c = Camera((0, -9, 1.2), fov=24, w=int(1800 * z), h=int(1800 * z), ss=2 if z > .5 else 1); g = Giant(3600, .045, .85, .62, .016, 6.5, 2.4, .16, 1., 3.3, 21, .55); o = half(c, lambda q: run('giant', g, q, 5, COOL)) if DIV > 2 else run('giant', g, c, 5, COOL); W = cool(3600).max(); return D.develop(o[..., :3] + sky(c) * o[..., 4:5] * W * .5, 3.0, W, c.deg, 1.8, 1.2, wb=light(6500)), 'red supergiant'
def v_rgb(z): return star_view('red giant', z)
def fast(w):
    """Roche shape in polar-radius units for a spin of w times critical at the equator."""
    from shape import rotating
    s = rotating(w); n = unit(np.random.default_rng(1).normal(size=(4000, 3))); p = n * s.radius(n)[:, None]; return Roche(s.o2, 0, 1e6, 0, s.level, 1.02 * s.req), float(np.mean(np.linalg.norm(s.grad(p), axis=1)))


def v_ostar(z):
    """O star with its wind. Colour: blue starlight scattered by electrons (as density), H-alpha red and ionised helium 468.6 nm blue (as density squared)."""
    R, g = fast(.55); c = Camera((-4, -17, 13), fov=32, w=int(1600 * z), h=int(1067 * z), ss=1); w = Wind(36000, .035, .010, .02, .80, 5.0, 16, .32, 7.3, .8, 0, 0, R, g, 9); W = light(36000).max()
    g_, hard = split(c, lambda k: run('wind', w, k, 6)); q = g_.copy(); q[..., :3] += hard[..., :3]; q[..., 5:6] *= hard[..., 5:6]
    l = q[..., 3:4]; glow = q[..., :3] * (1 + 1.2 * (q[..., 5:6] > 0)); o3 = glow + W * (q[..., 5:6] * 0 + l * (np.array([1., .10, .07]) * .10 + np.array([.10, .22, 1.]) * .05) + (q[..., 5:6] > 0) * 0); return D.develop(o3 + sky(c, 6) * q[..., 5:6] * W * .10, 6.0, W, c.deg, .8), 'O star'
def v_be(z):
    R, g = fast(.92); c = Camera((-2, -20, 5.5), fov=34, w=int(1800 * z), h=int(1200 * z), ss=2 if z > .5 else 1); w = Wind(17000, .004, .002, .0, .7, 0, 9, .32, 2.3, .8, 0, 2.2, R, g, 12); o = run('wind', w, c, 6); W = light(17000).max(); return D.develop(o[..., :3] + W * o[..., 3:4] * HAL * 1.1 + sky(c, 7) * o[..., 5:6] * W * .3, 5.0, W, c.deg, 1.4), 'Be star'
def v_wr(z):
    c = Camera((-3, -46, 6), fov=36, w=int(1800 * z), h=int(1200 * z), ss=2 if z > .5 else 1); w = Wind(90000, 1.1, .30, .5, 1.1, 1.6, 24, .22, 9.1, 1., 1, 0, Roche(), 1, 17); o = run('wind', w, c, 6); W = light(50000).max(); o3 = o[..., :3] + W * (o[..., 3:4] * np.array([.40, .66, 1.]) * .22 + o[..., 4:5] * np.array([1., .32, .10]) * .34); return D.develop(o3 + sky(c, 8) * o[..., 5:6] * W * .07, 6.0, W, c.deg, 1.5), 'Wolf-Rayet'
def v_carbon(z):
    """Carbon star in its dust: deep red star (carbon molecules take out blue and green), thin broken shells lit from inside and, far out, by the light of the sky."""
    c = Camera((-20, -230, 40), fov=36, w=int(1600 * z), h=int(1200 * z), ss=1); s = Shell(2600, 5., 95, 2.6, 7.5, 2., .5, 31); g, o = split(c, lambda q: run('shell', s, q, 4, COOL), 1); on = o[..., :1] > 0; o[..., :3] = o[..., :3] * g[..., 3:4] + g[..., :3]; o[..., 3:4] = g[..., 3:4] * ~on; W = cool(2600).max(); hue = np.array([1., .62, .36]); return D.develop(o[..., :3] * hue + sky(c, 9) * o[..., 3:4] * W * .002, 13.0, W, c.deg, .8), 'carbon star'


def pair_setup(t=0., q=3.6, T1=3900., T2=13500., r2=.105, rd=.27, **k):
    from shape import Roche as PR; from vary import stream
    r = PR(1 + q, q, 1.0, level=1.0); x = np.linspace(.05, .97, 4000); p = np.zeros((4000, 3)); p[:, 0] = x; v = r.pot(p); L1 = x[np.argmin(v)]; lev = v.min(); R = Roche(1 + q, q, 1, q / (1 + q), lev * (1 + 1e-4), L1 + .002)
    s = stream(q, n=1500, dt=.002); d = np.linalg.norm(s[:, :2] - [1, 0], axis=1); k_ = np.argmax(d < rd * .97) if (d < rd * .97).any() else np.argmin(d); s = s[:k_ + 1]; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]); u = np.linspace(0, ln[-1], 36); P = np.stack([np.interp(u, ln, s[:, 0]), np.interp(u, ln, s[:, 1]), u, u * 0], -1); path = arr(P)
    n = unit(np.random.default_rng(2).normal(size=(3000, 3))); g1 = np.mean([np.linalg.norm(r.grad(a * .27)) for a in n[:400]])
    a = Pair2(R, T1, float(g1), T2, r2, rd, .10, 42., 120., t, .95, 36, path[1], 13); m = SpotSet(seed=13, cover=.13, t_star=T1, companion=(1, 0, 0), size=.085, belts=(10, 50)); a.spots = ct.addressof(m.c); a.keep = (path, m); return a


def v_donor(z): return v_pair(z, eye=((.02, -.03, -.03), 12, 1500, 1500, 1.9))
def v_pair(z, t=0., eye=((.56, -.03, -.03), 31, 1800, 1125, .7)):
    P = pair_setup(t); at, fov, w, h, st = eye; c = Camera((1.75, -3.1, 1.35), at, fov=fov, w=int(w * z), h=int(h * z), ss=2 if z > .5 else 1); o = half(c, lambda q: run('pair', P, q, 5, COOL)) if DIV > 2 else run('pair', P, c, 5, COOL); W = cool(3900).max(); return D.develop(o[..., :3] + W * o[..., 3:4] * HAL * 1.2 + sky(c, 11) * o[..., 4:5] * W * .3, st, W, c.deg, 1.4, 1.1, wb=light(7500)), 'mass transfer'
class Front(ct.Structure): _fields_ = [('k', f32 * 3), ('a', f32 * 3)] + [(k, f32) for k in 'nose wa wb mass shock'.split()] + [('seed', ct.c_uint32)]
def front(k, a, nose, wa, wb, mass, shock=1.17, seed=5): k = unit(np.array(k, float)); a = np.array(a, float); a = unit(a - k * (a @ k)); return Front((f32 * 3)(*k), (f32 * 3)(*a), nose, wa, wb, mass, shock, seed)
def rope(direction, axis, height, width=.55, legs=.16, twist=1.2, n=48, mass=6e8, front=1., core=1., seed=5, fat=.36):
    """A loop-shaped rope: two legs on the star, a round top at `height`. Rows of the kernel's path."""
    k = unit(np.array(direction, float)); a = np.array(axis, float); a = unit(a - k * (a @ k)); nn = n; n = 40 * n; u = np.linspace(-1, 1, n); h = height; y = np.sin(np.pi * .5 * u) * legs * (1 - np.abs(u)**6 * 0); ang = u * (np.pi * .5 + .55); cen = 1 + (h - 1) * .58; rad = (h - 1) * .42
    x = np.where(np.abs(u) < .62, cen + rad * np.cos(ang), 0); y = np.where(np.abs(u) < .62, rad * np.sin(ang) * width * 2, 0); i = np.abs(u) >= .62; e0 = cen + rad * np.cos(.62 * (np.pi * .5 + .55)); e1 = rad * np.sin(.62 * (np.pi * .5 + .55)) * width * 2; f = (np.abs(u) - .62) / .38; x = np.where(i, e0 + (.97 - e0) * f, x); y = np.where(i, np.sign(u) * (e1 + (legs - e1) * (3 * f * f - 2 * f**3)), y)
    ker = np.exp(-np.linspace(-2.5, 2.5, n // 5 | 1)**2); ker /= ker.sum(); pad = len(ker) // 2; soft = lambda v: np.convolve(np.r_[2 * v[0] - v[pad:0:-1], v, 2 * v[-1] - v[-2:-pad - 2:-1]], ker, 'valid'); x, y = soft(x), soft(y); x = np.maximum(x, .97)      # no corner where the arch meets the legs
    j = np.linspace(0, n - 1, nn).round().astype(int); x, y, n = x[j], y[j], nn; p = x[:, None] * k + y[:, None] * a; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); r = np.linalg.norm(p, axis=1); w = fat * rad * 1.35 * (.16 + .84 * smoothstep(1., .55 * h + .5, r)) + .03; t = np.gradient(p, axis=0); nr = unit(np.cross(np.cross(a, k), t)); nr *= np.sign(np.sum(nr[n // 2] * k))                 # one turn of the frame for the whole rope: it can never flip
    P = arr(np.concatenate([p, s[:, None], w[:, None], nr], 1)); o = Rope(n, P[1], twist, mass, front, core, seed, (f32 * 3)(*k)); o.keep = P; return o


def eclipse(z, fronts=(), rmax=9., fov=26, dist=22., t=0., w=1800, h=1200, view=(1, .2, .12), max_=.35):
    s = CloseStar(1, 4570, seed=3); L = Look(s, t_hours=(s.cycle * max_ + 3) * 24 + t); L.bake(count=0, ng=72, ngh=30); c = Camera(unit(np.array(view, float)) * dist, fov=fov, w=int(w * z), h=int(h * z), ss=2 if z > .5 else 1); n = unit(np.random.default_rng(3).normal(size=(3000, 3))); b = np.zeros((3000, 3), np.float32); LIB.field_at(ct.byref(L.c), 3000, arr(n * L.c.rss * .98)[1], b.ctypes.data_as(fp)); rms = float(np.sqrt(np.mean(np.sum(b * n, 1)**2)))
    R = (Front * max(len(fronts), 1))(*fronts)
    def march(q): o = np.zeros((q.h, q.w, 3), np.float32); LIB.whitelight(ct.byref(L.c), ct.byref(q.c), f32(rmax), f32(rms), len(fronts), R, o.ctypes.data_as(fp)); return o
    return L, c, (half(c, march, 1) if c.w > HALF else march(c))


def v_eclipse(z):
    L, c, o = eclipse(z, dist=16, fov=26); x = (np.arange(c.w) + .5 - c.w / 2) * c.pix; y = (np.arange(c.h) + .5 - c.h / 2) * c.pix; rho = np.hypot(*np.meshgrid(x, y)) * 16; moon = rho > 1.025; P = proms(L.star, 14, 2); h = L.halpha(c, P)[..., :1] * (rho > 1.0)[..., None]; img = o[..., :1] * np.ones(3) * np.array([1., .99, .97]) + h * 1.4e-5 * 9 * np.array([1., .16, .32]); img = img * moon[..., None]; return D.develop(img + sky(c, 14) * 2.5e-9 * moon[..., None], 4.3, 1e-6, c.deg, .6), 'eclipse'
def v_cme(z):
    k, a = unit(np.array([.25, -1, .30])), (1, .30, .55); R = rope(k, a, 5.2, n=64, width=.5, twist=1.1, mass=9e6, core=.42); F = front(k, a, 7.6, 3.2, 2.4, 1.0e8, seed=5); L, c, o = eclipse(z, [F], dist=30, fov=28, rmax=12, w=1600, h=1067); th = TH.draw(c, TH.rope_threads(R, c.eye, wisps=.12))
    x = (np.arange(c.w) + .5 - c.w / 2) * c.pix; y = (np.arange(c.h) + .5 - c.h / 2) * c.pix; rho = np.hypot(*np.meshgrid(x, y)) * 30; m = smoothstep(1.55, 1.75, rho)[..., None]; img = (o[..., :1] + o[..., 2:3] + th) * np.array([1, .985, .96]); return D.develop(img * m + sky(c, 15) * 4e-10 * m, 4.0, 6e-8, c.deg, .6), 'ejection'
def v_flare(z, age=.9):
    L0 = sun(); m, ax, sp = region(L0); L = sun(flare=[*m, L0.t - age, .75 * sp, 1., 0, 0]); L.bake(n=48, nh=28, near=m, count=2, ng=40, ngh=16); c = over_view(m, ax, 1.2, np.degrees(2 * np.arctan(1.5 * sp / 1.2)), int(1800 * z), int(1200 * z), tilt=1.0, turn=.5, ss=2 if z > .5 else 1); e = corona(L, c, m, ax, sp, flare=True); x = e[..., 1:2] * G171; return D.develop(x, 2.6, D.meter(x, .03), c.deg * .5), 'flare'
def mdwarf(t=0., flare=True):
    s = CloseStar(.2, 1200, period_days=.8, seed=5); L = Look(s, t_hours=t); m, ax, sp = region(L, 0); L.m, L.ax, L.sp = m, ax, sp; return L
def v_mdwarf(z):
    """Active red dwarf: the spotted surface in visible light, its hot loops in false colour over it (9.4 nm blue-white tops, 21.1 violet, 17.1 gold legs, 30.4 red feet)."""
    L = mdwarf(); v = unit(L.m * 1.0 + np.cross(L.m, L.ax) * .62 + L.ax * .35); c = Camera(v * 6.2, fov=28, w=int(1600 * z), h=int(1600 * z), ss=2 if z > .5 else 1); P = [p for p in L.star.at(L.t / 24)['pairs']]; P.sort(key=lambda p: -p.area); T0 = L.star.t0
    m = SpotSet(seed=15, cover=.02, t_star=T0, size=.03); poles = [(q, s, 0) for q, s, _ in L.poles]; m.keep = [arr(np.array([q[k] for q, _, _ in poles])) for k in range(3)] + [arr(np.array([s for _, s, _ in poles]))]; m.c.np_ = len(poles); m.c.px, m.c.py, m.c.pz, m.c.pq = (m.keep[k][1] for k in range(4)); m.c.tu, m.c.tp, m.c.width = .74, .91, .0032      # the star's own buried poles, so loops stand on the spots seen
    o = ball(c, T0, .004, .05, spots=m, seed=4, tab=COOL); th = TH.draw(c, TH.warm_loops(L, P[:24])); W = cool(T0).max(); e = th[..., :5] @ (np.array([[1., .16, .05], [1., .60, .12], [.55, .80, .75], [.48, .36, 1.], [.45, .72, 1.]]) * np.array([.5, 1., 1., 1.2, 9.])[:, None]); e = e / D.meter(e, .04) * W * .16
    return D.develop(o[..., :3] + e + sky(c, 16) * o[..., 4:5] * W * .12, 1.25, W, c.deg, 1., 1.15), 'M dwarf'


class Brown(ct.Structure): _fields_ = [(k, f32) for k in 'tdeep ttop bands t tilt az oval glow'.split()] + [('seed', ct.c_uint32)]
class Dead(ct.Structure): _fields_ = [(k, f32) for k in 'T rin rout tau t'.split()] + [('seed', ct.c_uint32)]
class Neb(ct.Structure): _fields_ = [(k, f32) for k in 'star tau t'.split()] + [('seed', ct.c_uint32)]


def v_brown(z):
    """Brown dwarf of 1300 K in near visible light. Hue: a black body with the yellow taken out by the broad sodium and potassium lines (from memory), so it is a dull magenta-red."""
    c = Camera((0, -7, 1.9), fov=22, w=int(1500 * z), h=int(1500 * z), ss=3 if z > .5 else 2); o = run('brown', Brown(1550, 1285, 8., 9., .24, -1.75, .33, 1., 12), c, 5); y = (o[..., :3] @ D.LUM)[..., None]; W = float(np.quantile(y[y > 0], .97)); hue = np.array([1., .24, .27]); hue = hue / (hue @ D.LUM); hot = np.array([1., .36, .24]); hot = hot / (hot @ D.LUM); k = np.clip(y / W, 0, 1); img = y * (hue * (1 - k) + hot * k); H = np.array([1., .13, .34]) / (np.array([1., .13, .34]) @ D.LUM)
    return D.develop(img + W * .5 * o[..., 3:4] * H + sky(c, 21) * o[..., 4:5] * W * .10, 1.2, W, c.deg, .8, 1.1), 'brown dwarf'
def v_whitedwarf(z):
    """White dwarf of 17,000 K with a ring of torn asteroids. The ring is ten thousand times fainter than the star, so the star is printed far over white, as a camera would see it."""
    c = Camera((-14, -118, 21), fov=42, w=int(1600 * z), h=int(1000 * z), ss=3 if z > .5 else 2); o = run('dead', Dead(17000, 17., 62., 2.2, 1., 5), c, 5); W = light(17000).max(); ring = float(np.quantile((o[..., :3] @ D.LUM)[(o[..., 4] < .5) & ((o[..., :3] @ D.LUM) < .1 * W)], .6)); star = np.minimum(o[..., :3], ring * 5000); return D.develop(star + ring * o[..., 3:4] * np.array([1., .10, .06]) * .5 + sky(c, 22) * o[..., 4:5] * ring * 2, 1.6, ring, c.deg, .8, 1.1), 'white dwarf with rubble'
def v_wrneb(z):
    """Nebula round a Wolf-Rayet star, a light-year or two in radius: hydrogen and nitrogen lines red-orange, scattered starlight blue-white; the star itself is a point."""
    c = Camera((-.5, -5.4, .9), fov=30, w=int(1600 * z), h=int(1300 * z), ss=1); o = half(c, lambda q: run('neb', Neb(1, 1.3, 0, 7), q, 5), 1) if c.w > HALF else run('neb', Neb(1, 1.3, 0, 7), c, 5); k = float(np.quantile(o[..., 0], .97)); img = o[..., :1] / k * np.array([1., .225, .10]) + o[..., 1:2] / k * np.array([.25, .55, .85]) * 1.4 + o[..., 2:3] * np.array([.55, .75, 1.]) * .010; s = sky(c, 23, 1.) * o[..., 4:5] * 5; p = ((np.array([0, 0, 0.]) - c.eye) @ np.array([c.r, c.u, c.f]).T); x, y = c.w / 2 + p[0] / p[2] / c.pix, c.h / 2 - p[1] / p[2] / c.pix; Y, X = np.mgrid[:c.h, :c.w]; s += (np.exp(-((X + .5 - x)**2 + (Y + .5 - y)**2) / (2 * (1.3 * z)**2)) * 900 / (1.3 * z)**2 * (c.w / 1600)**2)[..., None] * np.array([.72, .88, 1.15])
    return D.develop(img + s, 2.0, 1., c.deg, 1., 1.), 'Wolf-Rayet nebula'


# ---- one picture frame for every kind ------------------------------------------------------------------------------------------
def ball(c, T, cell=0., rms=0., life=1., t=0., spots=None, hot=(), disc=(0, 0, 0, 0), seed=1, tab=None):
    h = arr(np.array(hot, np.float32).reshape(-1, 8)); b = Ball(T, cell, rms, life, t, 0, 0, ct.addressof(spots.c) if spots else None, len(hot), h[1], *disc, seed); b.keep = h; return run('ball', b, c, 5, tab)


def cepheid(ph):
    """Radius (mean 1), temperature and brightness phase of a classical Cepheid of 5 days. Temperature climbs in a quarter of the cycle and falls slowly;
    the star is smallest just before maximum light. Shape and 5500-6700 K from memory; radius swing +-5 % (4.8 of 43 solar radii, search extract)."""
    ph = np.asarray(ph) % 1.; x = np.array([0, .08, .18, .30, .45, .60, .72, .82, .90, .96, 1.]); T = np.array([6650, 6480, 6180, 5900, 5680, 5540, 5500, 5580, 5950, 6480, 6650]); r = np.array([.968, .985, 1.012, 1.036, 1.048, 1.036, 1.008, .975, .953, .955, .968]); return float(np.interp(ph, x, r)), float(np.interp(ph, x, T))


def warm(img, T):
    """Cool stars: keep the brightness, use the hue molecules leave (see cool_table)."""
    h = cool(T); return (img[..., :3] @ D.LUM)[..., None] * h / (h @ D.LUM)


KINDS = ['red dwarf', 'Sun', 'young star', 'pulsating star', 'red giant', 'supergiant', 'fast hot star', 'O star', 'white dwarf']


def kind(name, w, ss=2, h=None, zoom=1., t=0.):
    """Linear light of one star in one unit for all kinds (radiance / 1e6 cgs), its disc centre level, and stops for its own exposure. The disc
    fills the same share of the frame for every kind; the true sizes differ by a factor of 50,000."""
    h = h or w; cam = lambda e, f: Camera(e, fov=f / zoom, w=w, h=h, ss=ss); q = lambda i: np.array([light(6500)]) * 0
    if name == 'red dwarf': m = SpotSet(seed=15, cover=.09, t_star=3150, size=.05, belts=(10, 55), polar=.12, width=.0007); o = ball(cam((0, -7, 1.6), 24), 3150, .004, .03, seed=4, spots=m, tab=COOL); return o[..., :3], cool(3150), 1.25, o[..., 4:], 1.
    if name == 'Sun': L = sun(); o = L.photosphere(cam(unit(np.array([1, .2, .12])) * 7, 30)); return o[..., :3], L.white, 2.8, 1 - o[..., 3:], 1.
    if name == 'young star':
        c = cam((3.5, -23, 9.5), 32); m = SpotSet(seed=26, cover=.15, t_star=4100, size=.13, belts=(15, 60)); v, land, a = TH.funnels(tilt=.32, azimuth=-1.1, n=6000, rin=4.6); hot = [[*unit(p), .040, 7600, 1.6, .055 * k, 0] for p, k in zip(land[::25], a[::25])]; o = ball(c, 4100, .02, .06, spots=m, hot=hot, disc=(5., 17., 1500., 5.), seed=6, tab=COOL); g = TH.draw(c, v); W = cool(4100); x = 1 - np.exp(-g * 3.4); return o[..., :3] * (1 - .35 * x) + W.max() * x * np.array([1., .30, .34]) * .42, W, 3.4, o[..., 4:], .9
    if name == 'pulsating star': r, T = cepheid(t); o = ball(cam((0, -7 / r, 1 / r), np.degrees(2 * np.arctan(np.tan(np.radians(15)) * r / 1.0)) if 0 else 30), T, .030, .10, life=.4, t=t, seed=9); return o[..., :3], light(T), 2.8, o[..., 4:], 1.
    if name == 'red giant': o = ball(cam((0, -7, .9), 24), 4300, .046, .17, life=1., t=1.3, seed=5, tab=COOL); return o[..., :3], cool(4300), .85, o[..., 4:], 1.      # 13 solar masses of light at log g 1.6: granules follow T / g, so a twentieth of the radius
    if name == 'supergiant': g = Giant(3600, .045, .85, .62, .016, 6.5, 2.4, .16, 1., 3.3, 21, .55); k = cam((0, -7.4, 1.), 30); o = half(k, lambda q: run('giant', g, q, 5, COOL)) if DIV > 2 else run('giant', g, k, 5, COOL); return o[..., :3], cool(3600), 3.0, o[..., 4:], 1.5
    if name == 'fast hot star': R, g = fast(.955); W_ = Wind(15500, .0010, 0, .0, 0, 0, 9, .32, 2.3, .8, 0, 9., R, g, 12); o = run('wind', W_, cam((-1.6, -9.0, 3.1), 38), 6); W = light(15500); return o[..., :3] + W.max() * o[..., 3:4] * HAL * .26, W, 2.7, o[..., 5:6], .8
    if name == 'O star': R, g = fast(.5); W_ = Wind(36000, .035, .010, .02, .85, 2.6, 16, .32, 7.3, .8, 0, 0, R, g, 9); o = run('wind', W_, cam((-3, -13, 2.7), 30), 6); W = light(36000); return o[..., :3] + W.max() * (o[..., 3:4] * np.array([1., .12, .28]) * .5 + o[..., 4:5] * np.array([.25, .45, 1.]) * .6), W, 4.6, o[..., 5:6], 1.2
    if name == 'white dwarf': o = ball(cam((0, -7, .9), 30), 24000, 0, 0); return o[..., :3], light(24000), 3.0, o[..., 4:], 1.


def star_view(name, z, w=1600, h=1600): c = Camera((0, -7, 0), fov=30, w=int(w * z), h=int(h * z)); x, W, st, tr, gl = kind(name, int(w * z), 2, int(h * z)); return D.develop(x + sky(c, 30 + KINDS.index(name)) * tr * W.max() * .25, st, W.max(), c.deg, gl, 1.1), name
def v_dwarf(z): return star_view('red dwarf', z)
def v_young(z): return star_view('young star', z, 1800, 1200)
def v_fast(z): return star_view('fast hot star', z)
def v_kinds(z):
    """Top: one exposure for all, set for the Sun. Bottom: each star metered for itself."""
    w = int(520 * z); rows = [[], []]; sunw = sun().white.max()
    for n in KINDS:
        x, W, st, tr, gl = kind(n, w, 2, int(w * 1.15)); deg = 30 / w; print(n, f'{np.log2(W @ D.LUM / (sun().white @ D.LUM)):+.1f} stops from the Sun', flush=True); rows[0].append(D.develop(x, 3.0, sunw, deg, 1., 1.1)); rows[1].append(D.develop(x + sky(Camera((0, -7, 0), fov=30, w=w, h=int(w * 1.15)), 30) * tr * W.max() * .15, st, W.max(), deg, gl, 1.1))
    return np.concatenate([np.concatenate(r, 1) for r in rows], 0), 'kinds'
def v_pulse(z):
    w = int(560 * z); a = []; b = []; ref = light(6000).max()
    for i in range(8): x, W, *_ = kind('pulsating star', w, 2, w, t=i / 8); (a if i < 4 else b).append(D.develop(x, 2.3, ref, 30 / w, 1., 1.1))
    return np.concatenate([np.concatenate(a, 1), np.concatenate(b, 1)], 0), 'one cycle'
def v_exposures(z):
    """The same linear light at rising exposure, Sun above and supergiant below: texture first, glare last."""
    w = int(640 * z); out = []
    for n, st in (('Sun', (-1.2, .6, 2.6, 5.5, 9.)), ('supergiant', (-.6, 1.2, 3., 6., 9.5))): x, W, _, tr, gl = kind(n, w); s = sky(Camera((0, -7, 0), fov=30, w=w, h=w), 30) * tr * W.max() * .02; out.append(np.concatenate([D.develop(x + s, k, W.max(), 30 / w, 1., 1.15) for k in st], 1))
    return np.concatenate(out, 0), 'exposures'


def clip(name, out, n=48, w=.4):
    """Short films. The field and its baked lines are held for the few hours shown; every pattern on them moves with time."""
    import os; d = f'{out}/{name}'; os.makedirs(d, exist_ok=True); W, H = int(1800 * w), int(1200 * w); W -= W % 2; H -= H % 2
    if name == 'granules': L = sun(); q = unit(np.array([.35, -1, .08])); c = over_view(q, unit(np.cross([0, 0, 1], q)), .06, 26, W, H, tilt=.95); dt = .5 / n; f = lambda: D.develop(mono(L, L.photosphere(c, .16)), .9, L.white.max(), c.deg * .6, 1., 2.7, fill=True)
    if name == 'prominence': L = sun(); m = unit(np.array([1, -.6, .62])); ax = unit(np.cross([0, 0, 1], m)); P = [prom(m, ax * .9 + np.cross(m, ax) * .45, .26, .085, .009, 77, .1)]; c = limb_view(m, ax, .8, .0, 20, W, H, ss=1); dt = .8 / n; f = lambda: D.develop(ha(L, c, P) * RED, 3.0, .17, c.deg * .5, 1.3, 1.3)
    if name in ('flare', 'loops'):
        L0 = sun(); m, ax, sp = region(L0); fl = name == 'flare'; L = sun(flare=[*m, L0.t, .75 * sp, 1., 0, 0]) if fl else L0; L.bake(n=48, nh=28, near=m, count=2, ng=40, ngh=16); dt = (2.4 if fl else 2.0) / n
        c = over_view(m, ax, 1.2, np.degrees(2 * np.arctan(1.5 * sp / 1.2)), W, H, tilt=1.0, turn=.5, ss=1) if fl else limb_view(m, ax, 1.2, .0, np.degrees(2 * np.arctan(1.6 * sp / 1.2)), W, H, side=.5, aim=.4 * sp, ss=1); g = np.array([1., .62, .16]); q = lambda: corona(L, c, m, ax, sp, flare=fl)[..., 1:2] * g; L.c.t = L0.t + .9 * fl; ref = D.meter(q(), .03 if fl else .05); L.c.t = L0.t; f = lambda: D.develop(q(), 2.5, ref, c.deg * .5)
    t0 = L.c.t
    for i in range(n): L.c.t = t0 + i * dt; D.save(f'{d}/{i:03d}.png', f())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '16', '-i', f'{d}/%03d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', f'{out}/clip-{name}.mp4'], check=True)


if __name__ == '__main__':
    out = sys.argv[1]; z = float(sys.argv[2]); names = sys.argv[3:] or [k[2:] for k in list(globals()) if k.startswith('v_')]
    if os.environ.get('LOOK_Q') == 'fast': fast_mode(); os.environ['LOOK_Q'] = '.4'
    LIB.quality(f32(float(os.environ.get('LOOK_Q', 1)))); TH.SHARE = 1. if float(os.environ.get('LOOK_Q', 1)) >= 1 else .35
    if names[0].startswith('clip-'): clip(names[0][5:], out, w=z); sys.exit()
    for n in names: t = time.time(); im, note = globals()['v_' + n](z); D.save(f'{out}/{n}.png', im); np.savez(f'/dev/shm/{n}.npz', **D.LAST); print(n, im.shape, f'{time.time() - t:.0f} s', flush=True)
