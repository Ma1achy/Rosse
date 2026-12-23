"""Neutron stars, second pass: heat maps from a field with many buried poles, and fed magnetic poles. Kernel: star2.cpp.
`python star2.py OUT [names]`; W, SPP as in scenes2.py."""
from scenes2 import *
import scenes2 as S2
from ns import lens_images
from scipy.ndimage import gaussian_filter
NN = [n.strip() for n in re.search(r'struct Neutron \{.*?float (.*?);', open(os.path.join(HERE, 'star2.cpp')).read(), re.S).group(1).split(',')]
class CNeutron(ct.Structure): _fields_ = [(n, f32) for n in NN]
class CMap(ct.Structure): _fields_ = [('T', fp), ('nv', ct.c_int), ('nu', ct.c_int)]
SLIB = build('star2'); R_KM, MASS = 12., 1.4; M_ = 1.4766 * MASS / R_KM
SOFT = xray_table([(.2, .5), (.5, 1.), (1., 2.5)], .098); MID = xray_table([(.5, 2.), (2., 5.), (5., 12.)], 1.7); COL = xray_table([(.5, 3.), (3., 8.), (8., 30.)], 2.2)


def sph(colat, lon): return np.array([np.sin(colat) * np.cos(lon), np.sin(colat) * np.sin(lon), np.cos(colat)])


def poles(seed=3, tilt=.6, dip=.55, belts=((14, 26, .16, .85, 1.0), (46, 18, .075, .42, .62), (170, 9, .032, .15, .34)), loose=((160, .06, .22),)):
    """Buried poles. The Hall drift draws crustal field out into long belts of alternating sign, so poles are laid along arcs, each with a partner of
    the other sign beside it. belts: (arcs, poles per arc, depth, half length, rms field at the surface); loose: single poles (count, depth, rms)."""
    g = np.random.default_rng(seed); ax = sph(tilt, 0); P = [np.array([*(ax * .08), dip / .16]), np.array([*(-ax * .08), -dip / .16])]
    def add(x, q, d, b): q = np.asarray(q); q = q - q.mean(); amp = b / np.sqrt((q**2).sum() / 8 / d**2); P.extend(np.array([*u, k * amp]) for u, k in zip(x, q))
    for n, m, d, L, b in belts:
        X, Q = [], []
        for _ in range(n):
            c = LK.unit(g.normal(size=3)); e = LK.unit(np.cross(c, g.normal(size=3)) + .9 * np.cross([0, 0, 1.], c)); f = np.cross(c, e); s = np.linspace(-1, 1, m) * L * g.uniform(.6, 1.4); wob = np.cumsum(g.normal(0, 1, m)); wob = (wob - wob.mean()) * .28 * d + g.normal(0, .5) * s**2; q0 = g.lognormal(0, .45) * np.cos(np.linspace(-1.35, 1.35, m)) * (1 + .5 * g.normal(size=m))
            for sg in (1, -1): y = wob + sg * 1.15 * d; X += [LK.unit(c * np.cos(u) + e * np.sin(u) + f * v) * (1 - d * g.uniform(.85, 1.25)) for u, v in zip(s, y)]; Q += list(sg * q0)
        add(X, Q, d, b)
    for n, d, b in loose: add([LK.unit(v) * (1 - d) for v in g.normal(size=(n, 3))], g.normal(size=n), d, b)
    return np.array(P, np.float32)


def heat_map(seed=3, tilt=.6, Tp=1.05e6, floor=.44, conduct=.007, caps=(), nv=1024, fault=0., **k):
    """Temperature on a (colatitude, longitude) map. T^4 = Tp^4 (cos^2 + floor^4 sin^2) x (field strength)^0.2: heat runs along the field, hardly across it.
    Then the map is spread over `conduct` radians: heat also leaks sideways through the outer crust, over about its thickness (100 m at the heat blanket)."""
    P = poles(seed, tilt, **k); nu = 2 * nv; br, bt = np.zeros((nv, nu), np.float32), np.zeros((nv, nu), np.float32); SLIB.crust(len(P), arr(P.T.copy())[1], nv, nu, br.ctypes.data_as(fp), bt.ctypes.data_as(fp))
    b2 = br**2 + bt**2; c2 = br**2 / b2; f = np.sqrt(b2 / b2.mean()); t4 = (c2 + floor**4 * (1 - c2)) * np.clip(f, .15, 5)**.45 / 1.0
    th = np.pi * (np.arange(nv) + .5) / nv; ph = 2 * np.pi * (np.arange(nu) + .5) / nu; n = np.stack([np.sin(th)[:, None] * np.cos(ph), np.sin(th)[:, None] * np.sin(ph), np.broadcast_to(np.cos(th)[:, None], (nv, nu))], -1)
    if fault:      # a glitch: the crust slips along one long line and the heat of the slip comes up through it, first over the line, later beside it
        a, b = sph(1.75, .1), sph(1.35, 1.15); m = LK.unit(np.cross(a, b)); w = n @ m + .018 * np.sin(9 * np.arctan2(n @ a, n @ np.cross(m, a))) + .009 * np.sin(23 * np.arctan2(n @ a, n @ np.cross(m, a)) + 1); along = np.arctan2(n @ np.cross(m, a), n @ a); e = 1 / (1 + np.exp(-(along + .1) / .05)) / (1 + np.exp((along - 1.35) / .07)); t4 = t4 + fault * e * (np.exp(-(w / .016)**2) + .30 * np.exp(-(w / .055)**2)) * (.55 + .45 * c2)
    out = t4
    def spread(x, s): # wider in longitude toward the poles, by rows of equal latitude
        y = np.empty_like(x); lat = np.sin(th)
        for i in range(0, nv, 8): j = slice(max(i - 0, 0), i + 8); y[j] = gaussian_filter(x[j], (0, min(s / max(lat[min(i + 4, nv - 1)], .02) * nu / (2 * np.pi), nu / 6)), mode=('nearest', 'wrap'))
        return gaussian_filter(y, (s * nv / np.pi, 0), mode='nearest')
    out = .75 * spread(out, conduct) + .25 * spread(out, 3.2 * conduct); t4 = out * Tp**4
    for c in caps:   # heated by the pair current from outside: shape from the foot of the open field lines, edge as wide as heat spreads sideways, brighter where the field stands upright
        d, e = c['at'], c.get('edge', .16) * c['r']; u = LK.unit(np.cross([0, 0, 1.], d)); v = np.cross(d, u); x, y = n @ u, n @ v; z = n @ d; ca, sa = np.cos(c.get('turn', 0)), np.sin(c.get('turn', 0)); w = np.arccos(np.clip(z, -1, 1)) / np.maximum(np.hypot(x, y), 1e-9); X, Y = (ca * x + sa * y) * w, (-sa * x + ca * y) * w
        lean = 1 + .10 * np.sin(2 * np.arctan2(Y, X) + 1.) + .05 * np.sin(3 * np.arctan2(Y, X)); q = np.hypot(X * c.get('squash', 1), Y) / lean; m = 1 / (1 + np.exp((q - c['r']) / (.42 * e)))
        if c.get('inner'): m = m / (1 + np.exp(-(np.hypot(X - c['shift'], Y) - c['inner']) / (.42 * e)))
        t4 = t4 + c['T']**4 * m**1.4 * (.45 + .55 * spread(c2 * np.clip(f, .3, 2)**.4, 1.5 * conduct)) * (.80 + .35 * np.minimum(q / c['r'], 1))
    return (t4**.25).astype(np.float32)


# The hot regions follow the published shape of PSR J0030+0451: a small spot and a long crescent in one hemisphere.
CAPS = [dict(at=sph(2.23, .45), r=.115, T=1.75e6, turn=1.2, squash=1.25), dict(at=sph(2.45, 2.75), r=.52, T=1.6e6, turn=.35, shift=.15, inner=.47, edge=.05)]


class Pulsar:
    def __init__(self, tmap, host=None, **k):
        self.N = CNeutron(); d = dict(M=M_, spin=0., t=0., ld=1., tilt=.6, col_h=0., col_w=.05, col_T=5e7, col_a=60., bub=.35, rin=1e3, fun_a=0., fun_w=.1, fun_T=8e6, arc=.5, irr=0., rmed=0., disc=0., step=.03, look=R_KM / 2.99792458e5); d.update(k)
        for n, v in d.items(): setattr(self.N, n, float(v))
        self.tmap = tmap; self.sys = host or _host()

    def render(self, cam, tab, gain, spp=None):
        s = self.sys; c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, spp or SPP); im = np.zeros((cam.h, cam.w, 3), np.float32); see = np.zeros((cam.h, cam.w), np.float32); n = np.zeros(2); m = s.maps(gain, sky().gal, tab); t = arr(self.tmap); sm = CMap(t[1], *self.tmap.shape)
        SLIB.star(ct.byref(self.N), ct.byref(s.P), ct.byref(m), ct.byref(sm), ct.byref(c), im.ctypes.data_as(fp), see.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); self.steps = (n[0], 0)
        return im.astype(float) + sky().project(cam, lens_images(self.N.M, np.linalg.norm(cam.eye))) / cam.pix**2 * see[..., None] * gain


_h = []
def _host():
    if not _h: _h.append(near_hole(star_age=3000.))
    return _h[0]


def cam(eye, fov, target=(0, 0, 0), up=(0, 0, 1)): return Camera(eye, target, fov, S2.W_, S2.W_ * 9 // 16, up)
def polar(r, colat, lon): return r * sph(np.radians(colat), np.radians(lon))
_maps = {}
def quiet_map(**k):
    key = str(sorted(k.items()))
    if key not in _maps: _maps[key] = heat_map(caps=CAPS, **k)
    return _maps[key]


def isolated(c, tab, wt, stops, gain, **k): s = Pulsar(quiet_map(**k), spin=.1, t=.3); w = light(tab, wt)[1]; return s, c, s.render(c, tab, w * gain), w, stops
def crust_near(): return *isolated(cam(polar(2.1, 118, 8), 62, target=(.25, -.1, -.35)), SOFT, 1.0e6, 2.5, 2e-4), 'Neutron star from 13 km up. Soft X-rays 0.2-0.5, 0.5-1, 1-2.5 keV as red, green, blue'
def crust_mid(): return *isolated(cam(polar(6.2, 108, 22), 40), SOFT, 1.0e6, 2.5, 2e-4), 'The same star from 60 km; bent light shows 75% of its surface'
def crust_far(): return *isolated(cam(polar(34, 100, 30), 22, target=(0, 3, 0)), SOFT, 1.0e6, 2.5, 4e-5), 'From 400 km'
def crust_eye(): return *isolated(cam(polar(6.2, 108, 22), 40), EYE, 1.0e6, 1.2, 2e-4), 'By eye'
def glitch(): return *isolated(cam(polar(4.2, 96, 40), 44), SOFT, 1.0e6, 2.5, 2e-4, fault=FAULT), 'Ten days after a glitch: heat from the slipped fault reaches the surface'


def fed(rin=9., rout=34., t=0., near=False):
    """An X-ray pulsar near its Eddington rate per pole: disc cut off by the field, curtains, and a column with height on each pole."""
    a = near_hole(hr=.055, levels=3, tex=.7, heat=.11, tau=60., dtex=1.); s = a; s.set(M=0, bh=0, rin=s.P.rd * rin / rout, lit=.5); r = np.exp(-np.arange(NR) * 13.8155 / (NR - 1)); s.Tr = 7.5e6 * (r * rout / rin)**-.75 * np.maximum(1 - .9 * np.sqrt(np.minimum(rin / rout / r, 1)), .05)**.25 * 1.35; s.set(t=t)
    m = heat_map(seed=8, Tp=8e6, floor=.6, nv=512); return Pulsar(m, s, tilt=.42, col_h=.24, col_w=.055, col_T=6.2e7, col_a=70., bub=.34, rin=rin, disc=rout, fun_a=60., fun_w=.085, fun_T=1.1e7, arc=.42, irr=1., rmed=rout * 1.35, t=t)
def column_near(): s = fed(); c = cam(polar(4.4, 72, -40), 42, target=(.35, -.05, .75)); w = light(COL, 2.6e7)[1]; return s, c, s.render(c, COL, w * 1e-4), w, 1.9, 'Accretion column on a magnetic pole, 2.9 km high: gas falls at half the speed of light, stops in a shock and sinks, shining through its sides. 0.5-3, 3-8, 8-30 keV'
def column_mid(): s = fed(); c = cam(polar(27, 66, -40), 44); w = light(MID, 1.05e7)[1]; return s, c, s.render(c, MID, w * 6e-6), w, 1.6, 'Accreting pulsar: the field cuts the disc off and guides its gas to both poles. 0.5-2, 2-5, 5-12 keV'


FAULT = .55
ALL = 'crust_near crust_mid crust_far crust_eye glitch column_near column_mid'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or ALL:
        t0 = time.time(); s, c, im, w, stops, note = globals()[n](); D.save('%s/%s.png' % (o, n), show(im, w, stops, None, c), note if S2.W_ > 1500 else None)
        if S2.W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'steps %.0f' % s.steps[0], 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
