"""Rings of ice, second pass: whole pictures. python3 swarmviews.py OUTDIR WIDTH name [name ...]  (names: keys of V)
Planet, sky and far sheet come from scene.py; single pieces, their motion and light from swarm/. One exposure per picture, no other touching up."""
import sys, os, time, copy, hashlib, numpy as np, nearby, swarm as W, scene as S, ringmodel as RM, develop as DV      # nearby: clears stale Numba files
from globe import xyz, screen
from scene import sun_at, View, norm
_S = screen(np.eye(3)[None])[0]; _SI = np.linalg.inv(_S); rgb = lambda X: np.asarray(X) @ _S; toxyz = lambda c: np.asarray(c) @ _SI
AT = dict(A=128e6, B=107e6, C=83.2e6, CD=119.5e6, uranus=51149e3, rock=6900e3 * 1.74, young=60268e3 * 2.02)
FLAT = dict(saturn=.09796, uranus=.0229, neptune=.0171, rock=.09796, young=.09796)
SUN = 4.9e-4                                                          # angular radius of the Sun at Saturn, rad
def pale(a, s=.80):
    """Tint of one piece: paler than the ring, because light that goes from piece to piece deepens the colour (first pass, section 2)."""
    y = a @ np.array([.2126, .7152, .0722]); return y + (a - y) * s
CAP = 2.4                                                             # layers drawn as pieces: under these nothing is seen from above, and a deeper pile would not fit into the ring's thickness
class Place:
    """One spot in one ring: rates, colour, depth, and the sheet's light on both faces."""
    def __init__(p, system, r_m, kind, sun, lon=40., dirn=1, seed=7, tau=None):
        p.system, p.r, p.kind, p.k = system, r_m, kind, W.KIND[kind]; Rm = system.R_km * 1e3; sh = system.sheets[0]; q = np.arange(-40, 41) + int((r_m / Rm - sh.r0) / sh.dr); q = np.clip(q, 0, sh.tau.size - 1); p.tau = float(sh.tau[q].mean()) if tau is None else tau; p.alb = np.minimum(pale(np.clip(rgb(xyz(sh.w[q].mean(0))), .003, .95)) * dict(C=1.3, CD=1.12).get(kind, 1.), .95);      # thin rings: rough, self-shaded pieces need a lighter skin than the smooth balls of the sheet's law to send back the same
        a = np.radians(lon); p.lon = lon
        p.er, p.ep = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); p.sun = np.array([sun @ p.er, sun @ p.ep, sun[2]]); p.om, ka, nu = W.rates(system.name, r_m, Rm); p.f = 1.
        if p.k['wake'] > 0:                                           # ropes leave gaps: more ice is needed for the same mean open sky, exp(-depth), as measured (Robbins and others 2010 find the same)
            gq = W.quantiles(W.pack(p.k, p.tau, p.om, ka, nu, dirn, seed, 1.)); lo, hi = 1., 4.
            for _ in range(30): p.f = .5 * (lo + hi); lo, hi = (p.f, hi) if np.exp(-p.f * p.tau * gq).mean() > np.exp(-p.tau) else (lo, p.f)
            p.f = min(p.f, 1.6)
        p.K = W.pack(p.k, min(p.f * p.tau, CAP), p.om, ka, nu, dirn, seed, W.eta(kind)); p.Rm = Rm
        mus = np.geomspace(.01, 1, 14); p.tab = S.RingTab(system, max(abs(p.sun[2]), 1e-3), mus); p.mus = mus; D = np.array([W.sun_at(f * e, z) for f in (-1, 1) for e in (15, 45) for z in (20, 110, 200, 290)]); L = p.sheet(D); p.lit, p.dark = (L[:8].mean(0), L[8:].mean(0)) if p.sun[2] > 0 else (L[8:].mean(0), L[:8].mean(0))
    def sheet(p, D):
        """The sheet's light along each ray direction."""
        sh = S.unpack(*p.tab.pack)[0]; return rgb(np.array([S.ring_light(sh, p.mus, p.tab.cn, p.system.power, p.system.surge, 0, p.system.par, p.r / p.Rm, 0., -d[0], -d[1], -d[2], p.sun, 2e3 / p.Rm, 0.)[1:] for d in D]))
    def stuff(p, planet=(.46, .41, .31), **k): return W.stuff(p.alb, p.k, p.f * p.tau, planet=(p.r, p.Rm, *planet), lit=p.lit, dark=p.dark, **k)
    def match(p, d, lamps, alt_sign=1., span=110., n=72, **k):
        """Light of a wide patch of pieces against the sheet along direction d. Used only far away, where one hands over to the other."""
        d = np.asarray(d, float).copy(); s = np.hypot(d[0], d[1]); e = max(abs(d[2]), .12); d = np.array([d[0] / s * np.sqrt(1 - e * e), d[1] / s * np.sqrt(1 - e * e), -alt_sign * e]); dist = 300.; key = hashlib.md5(repr((W.LIB._name, dist, span, n, p.K.round(9).tolist(), d.round(4).tolist(), p.alb.round(4).tolist(), p.sun.round(4).tolist(), k)).encode()).hexdigest()[:14]; fn = os.path.join(W.CACHE, f'match-{key}.txt'); eye = -d * dist
        if os.path.exists(fn): return float(open(fn).read()), None
        d = d; cam = W.look(eye, np.degrees(np.arctan2(d[1], d[0])), np.degrees(np.arcsin(d[2])), np.degrees(2 * np.arctan(span / 2 / dist)))
        r = 0.; m = int(np.clip(1.2 / p.tau, 3, 14))                    # thin rings: more patches, or a few large pieces decide
        for q in range(m): cam['eye'] = np.array([eye[0] + 7001. * q, eye[1] - 4003. * q, eye[2]]); r = r + W.render(p.K, cam, lamps, p.stuff(**k), n, n // 2, 2, fade=(1e-7, 2e-7), near=1., far=640., bounces=3, smooth=0, half=.02, steps=10)[0].mean((0, 1)) / m
        y = np.array([.2126, .7152, .0722]); g = float((p.sheet(d[None])[0] * getattr(p, 'tone', 1.) @ y) / max(r @ y, 1e-6)); open(fn, 'w').write(str(g)); return g, r
def shot(system, planet, r_m, kind, lon, alt, heading, pitch, sun, w=1600, ss=3, fov=60., roll=0., drift=(0., 0.), t=0., theta=SUN, flat=.098, H=1e-3, gain=(1., 1., 1.), moons=(), dirn=1, seed=7, lamps=None, g=None, place=None, gp=(.46, .41, .31), bounces=3, bg=None, smooth=2, shadow=True, fade=(.25, .8), suns=None, band=None, **kw):
    """suns: more stars, list of (direction in the planet's frame, angular radius, rgb); each lights planet, sheet and pieces. band: a row of BANDS, for bands other than the eye's."""
    h = w * 5 // 8 // 2 * 2; p = place or Place(system, r_m, kind, sun, lon, dirn, seed); cam = W.look((drift[0], drift[1], alt), heading, pitch, fov, roll); G = lambda v: v[0] * p.er + v[1] * p.ep + v[2] * np.array([0, 0, 1.]); e = ((r_m + drift[0]) * p.er + alt * np.array([0, 0, 1.])) / p.Rm; F, R, U = (G(cam[k]) for k in 'FRU')
    v = View(eye=e, look=e + F, fov=fov, sun=norm(sun), theta=theta, w=w, h=h, ss=2, roll=0., up=tuple(U))
    many = [(norm(sun), theta, (1., 1., 1.))] + list(suns or [])
    if band: p = copy.copy(p); y = p.alb.copy(); p.alb = np.array(band['alb'][kind]); k_ = p.alb / y; p.lit, p.dark = p.lit * k_, p.dark * k_; p.tone = k_
    if bg is None:
        M, TB = planet; a = dict(moons=moons, relief=.8); tau = plane_tau(system, v, flat); B, Q, c2 = 0., 0., None
        for d_, th, c_ in many:
            v2 = View(eye=e, look=e + F, fov=fov, sun=norm(d_), theta=th, w=w, h=h, ss=2, roll=0., up=tuple(U)); back, c2 = S.render(v2, M, TB, system, flat, H, hide=True, gain=gain, **a); ring, _ = S.render(v2, M, TB, system, flat, H, gain=(0., 0., 0.), **a); B = B + np.maximum(rgb(back), 0) * c_; Q = Q + np.maximum(rgb(ring), 0) * c_
        if band: B = B * np.array(band['planet']); Q = Q * k_ if not band.get('heat') else (-np.expm1(-tau / np.maximum(abs(cam_dz(v)), .01)))[..., None] * planck(band, (band['heat'][0] + .25 * band['heat'][1])**.25)
        bg = (B, np.dstack([Q, tau * p.f]), c2)
    loc = lambda q: np.array([q @ p.er, q @ p.ep, q[2]]); lamps = lamps or [dict(dir=loc(norm(d_)), rad=th, rgb=tuple(np.array(c_) * (S.planet_shadow(*e, norm(d_), 1 / (1 - flat), th, H) if shadow else 1.))) for d_, th, c_ in many]
    if band and band.get('heat'): kw.update(); g = 1.; hk = dict(mode=1., heat=(*band['heat'], *band['um'], band['ref'], 0.))
    else: hk = {}
    if band: gp = tuple(np.array(gp) * band['planet'])
    tan = np.tan(np.radians(fov / 2)); el = np.radians(pitch); d = cam['F']
    if g is None: far = -np.sign(alt) * max(np.sin(min(np.arctan(abs(alt) / 2500.) , 1.2)), abs(d[2]) if abs(pitch) > 30 else 0.); dd = np.array([d[0], d[1], 0.]) / np.hypot(d[0], d[1]) * np.sqrt(1 - far * far) + np.array([0, 0, far]); g, _ = p.match(dd, [dict(l, rgb=(1., 1., 1.)) for l in lamps[:1]], np.sign(alt), planet=(0, 0, 0)); g = float(np.clip(g, .3, 3.))
    L, op, info = W.render(p.K, cam, lamps, p.stuff(planet=gp, gain=g, night=(.012, .0105, .0075) if not band else (0, 0, 0), **hk), w, h, ss, back=bg[0], ring=bg[1], t=t, bounces=bounces, smooth=smooth, fade=fade, far=float(np.clip(2.6 * abs(alt), 1.2e4, 3e4)), **kw); return toxyz(np.maximum(L, 0)), op * bg[2], v, dict(info, gain=round(g, 3)), p, bg
def cam_dz(v):
    F, R, U = v.frame(); t = np.tan(np.radians(v.fov) / 2); x, y = np.meshgrid(((np.arange(v.w) + .5) / v.w * 2 - 1) * t, (v.h / 2 - np.arange(v.h) - .5) * 2 / v.w * t); return (F[2] + x * R[2] + y * U[2]) / np.sqrt(1 + x * x + y * y)
def planck(b, T): return np.array([np.expm1(14388 / (u * b['ref'])) / np.expm1(14388 / (u * T)) for u in b['um']])
BANDS = {  # screen red, green, blue = these wavelengths. Reflectances in the near infrared are RECALLED (shape of the Cassini VIMS ring spectra: deep ice bands at 1.5 and 2.0 um), not measured here
 'nir': dict(um=(2.0, 1.5, 1.1), planet=(.05, .20, .55), alb=dict(A=(.20, .29, .70), B=(.24, .34, .80), C=(.14, .17, .27), CD=(.17, .22, .42), young=(.10, .18, .84))),
 # heat: fourth powers of the cold side's temperature (65 K, warmed by Saturn) and of what full sun adds (balance at 9.58 au, 60 % sent back: 101 K)
 'heat': dict(um=(100., 50., 20.), ref=84., heat=(65.**4, 101.**4 - 65.**4, 0.), planet=(0., 0., 0.), alb=dict(A=(.1, .1, .1), B=(.1, .1, .1), C=(.1, .1, .1))),
}
def plane_tau(system, v, flat):
    """Depth of the main sheet where each pixel's ray meets the ring plane in front of the planet, else 0."""
    F, R, U = v.frame(); t = np.tan(np.radians(v.fov) / 2); x, y = np.meshgrid(((np.arange(v.w) + .5) / v.w * 2 - 1) * t, (v.h / 2 - np.arange(v.h) - .5) * 2 / v.w * t); d = F + x[..., None] * R + y[..., None] * U; d /= np.linalg.norm(d, axis=-1, keepdims=True); e = v.eye; q = -e[2] / np.where(abs(d[..., 2]) < 1e-9, 1e-9, d[..., 2]); P = e + q[..., None] * d; r = np.hypot(P[..., 0], P[..., 1]); sh = system.sheets[0]; k = np.array([1, 1, 1 / (1 - flat)]); a, b = d * k, e * k; A, B, C = (a * a).sum(-1), (a @ b), b @ b - 1; D = B * B - A * C; hit = np.where((D > 0) & (B < 0), (-B - np.sqrt(np.maximum(D, 0))) / A, 1e30); return np.where((q > 0) & (q < hit) & (q < 1e8), np.interp(r, sh.r0 + sh.dr * np.arange(sh.tau.size), sh.tau, 0, 0), 0.)
def finish(fn, L, cov, v, ev, scatter=.010, stars=12., star=False, knee=.45, au=9.58):
    if star: L = L + DV.star_disc(v, v.sun, v.theta) * cov[..., None] * xyz(np.ones(8))
    if os.environ.get('ROSSE_NPY'): np.save(fn[:-4] + '.npy', L.astype(np.float32))
    DV.save(fn, DV.picture(L, cov, v, au, ev, scatter, sky=False, extra=DV.stars(v) * cov[..., None] * stars, knee=knee)[0])
def N_(ring, alt, heading, pitch, ev, sun=(24, 74), **k): return dict(ring=ring, alt=alt, heading=heading, pitch=pitch, ev=ev, sun=sun, **k)
V = {  # the first pass's views, same places and cameras
 'h10km': N_('A', 1e4, 150, -52, 2.2, lon=150., fade=(.35, 1.)), 'h1km': N_('A', 1e3, 150, -42, 2.1, lon=150., fade=(.12, .4)), 'h100m': N_('A', 100, 158, -24, 1.9, lon=150.), 'h100m-b': N_('B', 100, 158, -24, 1.6, lon=150.), 'h10m': N_('A', 13, 165, -9, 1.5, lon=150.), 'h10m-b': N_('B', 14, 165, -9, 1.35, lon=150.),
 'sun-behind': N_('B', 10, 205, -9, 1.2), 'sun-side': N_('A', 7, 118, -4, 1.9, roll=5, drift=(140., -75.)), 'sun-ahead': N_('A', 6, 30, 4, 1.35, star=True, fov=66, scatter=.0022, drift=(140., -75.)),
 'planet-from-among': N_('A', 5, 172, 6, 1.4, fov=72, drift=(140., -75.)), 'c-ring': N_('C', 5, 160, -7, 1.8), 'division': N_('CD', 6, 130, -10, 3.6), 'a-unlit': N_('A', -11, 140, 8, 2.6, drift=(140., -75.)), 'close-frost': N_('B', 9.5, 130, -30, 1.6, fov=40), 'c-wide': N_('C', 60, 165, -20, 1.8),
 'sun-ahead-dark': N_('A', 6, -92, 5, 1.5, star=True, fov=66, scatter=.0022, lon=170., drift=(140., -75.)), 'in-shadow': N_('B', 9, 178, 1, 260., ss=5, lon=250., sun=(10, 74), fov=72, scatter=.004),
 # the camera looks away from Uranus here, so its own globe (not solved in this session) is not needed; its light is given its colour
 'uranus-away': N_('uranus', 8, 100, -8, 14., sun=(31, 74), sys='uranus', r=51149e3, au=19.2, gp=(.30, .44, .48)),
 'rock-among': N_('rock', 7, 160, -7, 1.9, sun=(22, 74), sys='rock', r=6900e3 * 1.74, au=.06, gain=(.24, .27, .38), star_size=.0040, gp=(.12, .12, .12)),
 'sun-side-nir': N_('A', 7, 118, -4, 2.4, roll=5, drift=(140., -75.), band='nir'), 'sun-side-heat': N_('A', 7, 118, -4, .42, roll=5, drift=(140., -75.), band='heat'),
 'two-suns': N_('A', 7, 118, -4, 1.7, roll=5, drift=(140., -75.), suns=[(sun_at(9, 178), .004, (.75, .30, .12))]),
 'c-wide-along': N_('C', 60, 90, -14, 1.8), 'a-wide-along': N_('A', 60, 90, -10, 1.6), 'a-wide-across': N_('A', 60, 0, -10, 1.9), 'b-wide-along': N_('B', 60, 90, -10, 1.4, lon=150.),
 'young-among': N_('young', 9, 150, -8, 1.1, sun=(27, 74), sys='young', drift=(90., 40.)),
}
def near(name, out, w, tag='', ss=None, **o):
    import views as VW; v = dict(V[name], **o); pk = v.get('planet', 'saturn'); s = getattr(RM, v.get('sys', 'saturn'))(); s.kind = s.kind if s.kind == 1 else 0; au = v.get('au', 9.58); t0 = time.time()
    L, cov, c, info, p, _ = shot(s, VW.planet(pk), v.get('r') or AT[v['ring']], v['ring'], v.get('lon', 40.), v['alt'], v['heading'], v['pitch'], sun_at(*v['sun']), w=w, ss=ss or v.get('ss', 4), fov=v.get('fov', 60.), roll=v.get('roll', 0.), drift=v.get('drift', (0., 0.)), t=v.get('t', 0.), flat=VW.FLAT[pk], H=VW.HS[pk], gain=v.get('gain', VW.GAIN[pk]), theta=v.get('star_size', S.RS / au), dirn=v.get('dirn', 1), fade=v.get('fade', (.25, .8)), suns=v.get('suns'), gp=v.get('gp', (.46, .41, .31)), band=BANDS.get(v.get('band')))
    finish(f'{out}/{name}{tag}.png', L, cov, c, v['ev'], v.get('scatter', .010), star=v.get('star', False), au=au); print(name, info, f'{time.time() - t0:.0f} s', flush=True)
if __name__ == '__main__':
    o, w = sys.argv[1], int(sys.argv[2]); os.makedirs(o, exist_ok=True)
    for n in sys.argv[3:]: near(n, o, w)
