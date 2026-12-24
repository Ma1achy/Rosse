"""Worlds nobody has seen up close: hot Jupiter, puffy planet, sub-Neptune, brown dwarf, helium planet, fast spinner, one losing its air. THEORETICAL.
Same flow, trace and decks; light = reflected star light (closed form for a semi-infinite scattering layer) + heat glow (Planck at the depth seen).
APPROXIMATE: one or two cloud populations by cover fraction; reflection from Hapke's isotropic two-stream form, checked to a few per cent PRIOR."""
import numpy as np
from dataclasses import dataclass, field
import decks, trace as TR, flow, columns as C
from flow import Flow, unit
from giants import camera, star_dir, rgb, smooth
from light import *
from optics import planck, star_irradiance, to_xyz
LAM = C.LAM

def H(mu, w):
    g = np.sqrt(1 - w); return (1 + 2 * mu) / (1 + 2 * mu * g)
def reflect(w, mu, mu0, g_ph=1.):
    """Radiance per unit irradiance from a deep layer of single-scattering albedo w."""
    m, m0 = np.maximum(mu, 1e-3)[:, None], np.maximum(mu0, 0)[:, None]; return np.where(m0 > 0, w / (4 * np.pi) * m0 / (m0 + m) * (g_ph - 1 + H(m, w) * H(m0, w)), 0)
def soft_term(mu0, H_R):
    """Star light just past the terminator, from scale height over radius."""
    e = np.sqrt(2 * H_R); return e * np.logaddexp(0, mu0 / e)

@dataclass
class Far:
    rec: decks.Record; flow: Flow; table: list; star: tuple          # star: K, R_sun, au
    cloud: list                                                      # single-scattering albedo at .40 .55 .70 um of cloud
    clear: list                                                      # and of the air where cloud is thin
    flat: float = 0.; T_day: float = 0.; T_night: float = 0.; shift: float = 0.; T_cloud: float = 0.; T_gap: float = 0.; contrast: float = 1.
    eddies: list = field(default_factory=list); window: float = 6.; streak: float = .25; day_clear: float = 0.; tail: float = 0.; cover: float = .5
def jets(*p): return np.array(p, float)
def make(name, ny=512):
    K = decks.KNOWN
    if name == 'hot':
        F = Flow('hot', 7.9e7, 3.3e-5, jets([-90, 0], [-65, -250], [-45, -500], [-25, 900], [0, 3600], [25, 900], [45, -500], [65, -250], [90, 0]), Ld=1.4e7, storms=6., storm_r=(3e6, 9e6), storm_q=.8, storm_life=.6, dt=1200., drag=5., pull=2., spinup=5., keep=3.2, ny=ny // 2, smooth=3., hold=0.)
        return Far(K['hot'], F, [[-90, .7, 0, .6], [-50, .6, 0, .7], [-25, .5, 0, .5], [0, .35, 0, .3], [25, .5, 0, .5], [50, .6, 0, .7], [90, .7, 0, .6]], (5700., 1.1, .035), [.80, .90, .93], [.50, .14, .10], T_day=2050., T_night=1050., shift=18., eddies=[(6e6, 260., .3), (2.5e6, 160., .15), (1e6, 90., .07)], window=2.4, day_clear=.8)
    if name == 'puffy':
        F = Flow('puffy', 1.2e8, 1.6e-5, jets([-90, 0], [-50, -300], [0, 2200], [50, -300], [90, 0]), Ld=3e7, storms=3., storm_r=(5e6, 1.4e7), storm_q=.8, dt=1800., drag=5., pull=2., spinup=6., keep=3.2, ny=ny // 2, smooth=4.)
        return Far(K['puffy'], F, [[-90, .6, 0, .5], [0, .55, 0, .3], [90, .6, 0, .5]], (5900., 1.2, .045), [.80, .93, .96], [.90, .72, .55], T_day=1500., T_night=950., shift=12., eddies=[(9e6, 200., .4), (3e6, 120., .2)], window=2.4, day_clear=.25)
    if name == 'subneptune':
        F = Flow('subneptune', 1.6e7, 2.2e-5, jets([-90, 0], [-60, 60], [-30, -30], [0, 220], [30, -30], [60, 60], [90, 0]), Ld=2.5e6, storms=8., storm_r=(5e5, 1.6e6), storm_q=.6, dt=2400., drag=8., pull=4., spinup=10., keep=6.2, ny=ny // 2, smooth=3.)
        return Far(K['subneptune'], F, [[-90, .75, 0, .5], [-60, .5, 0, .7], [-35, .65, 0, .6], [-12, .45, 0, .4], [0, .85, 0, .3], [12, .45, 0, .4], [35, .65, 0, .6], [60, .5, 0, .7], [90, .75, 0, .5]], (3300., .38, .09), [.93, .985, .985], [.90, .93, .62], eddies=[(9e5, 14., .8), (4e5, 9., .4), (1.8e5, 5., .2)], window=5., streak=.4)
    if name == 'dwarf':
        j = [[-90, 0]] + [[l, (1 if i % 2 else -1) * 90. * np.cos(np.radians(l))**.5 + (260 if abs(l) < 6 else 0)] for i, l in enumerate(np.arange(-77, 78, 11.))] + [[90, 0]]
        F = Flow('dwarf', 7e7, 4e-4, np.array(j, float), Ld=1.9e6, storms=170., storm_r=(7e5, 1.7e6), storm_q=.35, dt=3600., drag=12., pull=6., spinup=9., keep=4.2, ny=ny, smooth=1.5)
        L = np.arange(-90, 91, 5.5); return Far(K['dwarf'], F, [[l, .30 + .42 * np.exp(-(l / 24)**2) + .14 * np.sin(np.radians(l) * 16), 0, .8] for l in L], (3000., .1, 1e4), [.3, .3, .3], [.02, .02, .02], T_cloud=1180., T_gap=1750., flat=.06, eddies=[(1.6e6, 24., .6), (7e5, 15., .3), (3e5, 9., .15)], window=3.8, streak=.15)
    if name == 'helium':
        F = Flow('helium', 2.6e7, 3e-5, jets([-90, 0], [-55, 90], [-25, -40], [0, 350], [25, -40], [55, 90], [90, 0]), Ld=3e6, storms=5., storm_r=(6e5, 2e6), storm_q=.5, dt=2400., drag=8., pull=4., spinup=9., keep=6.2, ny=ny // 2, smooth=3.)
        return Far(K['helium'], F, [[-90, .35, 0, .4], [-40, .12, 0, .4], [0, .28, 0, .2], [40, .12, 0, .4], [90, .35, 0, .4]], (4600., .7, .05), [.94, .985, .985], [.975, .93, .86], eddies=[(1.3e6, 18., .8), (5e5, 10., .4)], window=5., streak=.10)
    if name == 'spinner':
        j = [[-90, 0]] + [[l, (1 if i % 2 else -1) * 45. + (220 if abs(l) < 4 else 25)] for i, l in enumerate(np.arange(-80, 81, 6.4))] + [[90, 0]]
        F = Flow('spinner', 7.4e7, 4.2e-4, np.array(j, float), Ld=1.3e6, storms=120., storm_r=(4.5e5, 1.1e6), storm_q=.3, dt=3600., drag=30., pull=8., spinup=12., keep=6.2, ny=ny, smooth=1.)
        L = np.arange(-90, 91, 3.2); return Far(K['jupiter'], F, [[l, np.clip(.5 + .40 * np.sin(np.radians(l) * 28 + .6) + .28 * np.sin(np.radians(l) * 17 + 2.) + .18 * np.sin(np.radians(l) * 47), .02, 1.) * np.cos(np.radians(l))**.4, 0, .7] for l in L], (6800., 1.4, 1.6), [.955, .992, .996], [.62, .84, .95], flat=.30, eddies=[(9e5, 9., .9), (4e5, 6., .45), (1.8e5, 3.5, .2)], window=5., streak=.12)
    if name == 'losing':
        f = make('puffy', ny); f.flow.name = 'losing'; f.tail = 1.; f.star = (3400., .45, .028); f.clear = [.93, .80, .5]; return f
NAMES = 'hot puffy subneptune dwarf helium spinner losing'.split()

def spec(a): return np.interp(LAM, [.40, .55, .70], a)
def globe(name, px=1000, lon=0., lat=0., phase=60., tilt=6., half=1.1, ss=2, star_seed=5, center=(0., 0.), roll=0., W=None, sub=0.):
    w = make(name); F = w.flow; W = W or TR.Weather(F, w.table, eddies=w.eddies, memory=(2.5, .7) if F.keep > 4 else (1.2, .5), window=w.window); n = px * ss; a = (np.arange(n) + .5) / n * 2 * half - half; u, v = np.meshgrid(a + center[0], -a + center[1]); Cm = camera(lon, lat, roll); s = star_dir(phase, tilt)
    pole = Cm @ np.array([0, 0, 1.]); q = 1 / (1 - w.flat)**2 - 1; op = u * pole[0] + v * pole[1]; A = 1 + q * pole[2]**2; b = q * op * pole[2]; c = u * u + v * v + q * op * op - 1; dd = b * b - A * c; on = dd > 0; z = (-b + np.sqrt(np.maximum(dd, 0))) / A
    X = np.stack([u, v, z], -1)[on]; N = X + q * (X @ pole)[:, None] * pole; N /= np.linalg.norm(N, axis=1, keepdims=True); P = np.ascontiguousarray(N @ Cm); km = 2 * half / n * F.R / 1e3; o = W(P, None, km, (2., .8, .3) if F.keep > 4 else (.8, .35, .15), max(1., F.R / 6e7 * (4.5 if F.R > 7.5e7 and F.spin < 1e-4 else 1.5 if F.name == 'dwarf' else 1.))); n1, n2, n3 = o['n']
    mu, mu0 = N[:, 2], N @ s; H_R = 8.314 * max(w.rec.Teff, 60) / (w.rec.mu * 1e-3 * w.rec.gravity) / F.R; Es = star_irradiance(LAM, *w.star)
    lonh = np.arctan2(*(P @ np.cross([0, 0, 1.], Cm.T @ s / np.linalg.norm((Cm.T @ s)[:2])), P @ (Cm.T @ s)))             # angle east of the point under the star
    cos_hot = np.sqrt(np.maximum(1 - P[:, 2]**2, 0)) * np.cos(lonh - np.radians(w.shift)); cl = o['cloud'] + w.streak * (.6 * n1 + .36 * n2 + .12 * n3) + 1.2 * o['turn'] + 2. * o['fresh'] - w.day_clear * smooth(cos_hot + .10 * n1, -.15, .55)
    f = smooth(cl, -.15, 1.15); L = 0
    ev = np.ones_like(mu0); e_ = max(.55 * np.sqrt(2 * H_R), .012); m0 = e_ * np.logaddexp(0, mu0 / e_); ph = 1.      # light bends round by the air's own thickness
    if w.star[2] < 100: L = (reflect(spec(w.cloud), mu, m0, ph) * f[:, None] + reflect(spec(w.clear), mu, m0, .75 * (1 + (np.clip(s[2], -1, 1))**2)) * (1 - f)[:, None]) * Es * ev[:, None]
    if w.T_cloud: T = w.T_cloud + (w.T_gap - w.T_cloud) * (1 - f)**1.3 * (.90 + .10 * mu**.5); T = T * (.93 + .07 * mu**.5)
    elif w.T_day: T = (w.T_night**4 + (w.T_day**4 - w.T_night**4) * np.maximum(cos_hot, 0)**1.3)**.25 * (.94 + .06 * mu**.5); T = T * (1 + .05 * n1 * .5) + 330 * (1 - f) * (cos_hot < .3) * smooth(-cos_hot + .3, 0, .5)
    if w.T_cloud or w.T_day: L = L + planck(LAM[None], T[:, None])
    wb = rgb(star_irradiance(LAM, *w.star)[None])[0] if w.star[2] < 100 else np.ones(3); wb = (wb @ LUM) / wb                 # the camera is balanced to the planet's own star
    out = np.zeros((n, n, 3)); out[on] = rgb(L); r = np.sqrt(u * u + v * v)
    # air above the edge: grazing light through an exponential shell
    lim = (~on) & (dd > -.6); y = (r[lim] - 1) / H_R if w.flat == 0 else np.full(lim.sum(), 99.); tau = 1.2 * np.exp(-np.clip(y, 0, 50)); mu_l = (u[lim] * s[0] + v[lim] * s[1]) / r[lim]; fwd = .75 * (1 + s[2]**2) + 6 * np.exp(-(1 + s[2]) / .12)
    if w.star[2] < 100: out[lim] += rgb((1 - np.exp(-tau))[:, None] * spec(w.clear) * Es / (4 * np.pi) * fwd * smooth(mu_l, -np.sqrt(4 * H_R), np.sqrt(4 * H_R))[:, None])
    out *= wb
    if w.tail: out += tail_light(u, v, on, z, s, Es)
    img = out.reshape(px, ss, px, ss, 3).mean((1, 3)); cv = on.reshape(px, ss, px, ss).mean((1, 3)); return img + stars(px, px, 2 * half / px / 14, star_seed) * (1 - cv)[..., None]
def tail_light(u, v, on, z, s, Es, steps=70):
    """Escaping hydrogen: density 1/(r^2 v) near the planet, blown away from the star into a curved tail. Light: H-alpha (red) and scattered blue. Brightness THEORETICAL, drawn far above the true value of 1e-4 or less so that it can be seen."""
    from weather import fbm
    g = np.zeros(u.shape); e1 = -s; e2 = np.cross(s, [0, 1., 0]); e2 /= np.linalg.norm(e2); e3 = np.cross(s, e2)
    jit = np.random.default_rng(2).random(u.shape)
    for k in range(steps):
        w = -7 + 14 * (k + jit) / steps; X = np.stack([u, v, w], -1); r = np.linalg.norm(X, axis=-1); a = X @ e1; b = X @ e2 + .055 * np.maximum(a, 0)**1.6; c = X @ e3; wd = 1.0 + .34 * np.maximum(a, 0)**.8
        rho = np.exp(-(b * b + c * c) / wd**2) / wd**2 * smooth(a, -1.4, .8) * np.exp(-np.maximum(a, 0) / 9.) * .8 + np.exp(-(r - 1) / .32) * (r > 1) * 1.4; sh = 1 - .85 * (a > 0) * (1 - smooth(np.sqrt((X @ e2)**2 + c * c), .8, 1.25)); g += np.where((r > 1) & ~(on & (w < z)), rho * sh, 0) * 14 / steps
    return g[..., None] * np.array([1., .30, .42]) * (Es @ np.ones(8)) / 8 * 683 * .00028

if __name__ == '__main__':
    import sys, time; t = time.time(); name, out, px, kw = sys.argv[1], sys.argv[2], int(sys.argv[3]), eval('dict(' + (sys.argv[4] if len(sys.argv) > 4 else '') + ')'); ex = kw.pop('ex', None); X = globe(name, px, **kw); Y = X @ LUM; e = ex or .62 / np.percentile(Y[Y > Y.max() * .02], 85); save(out, film(glare(X), e)); np.save(out + '.npy', X.astype('f4')); print(name, 'exposure', e, time.time() - t)
