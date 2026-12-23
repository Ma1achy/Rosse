"""The ring record: rings of any tilt, warp, oval shape and direction round one planet, and the laws behind them. Whole-ring pictures at the end.
python3 ringrecord.py OUTDIR WIDTH name [name ...]     names: retro-warped, two-ways, dense-cross, young-debris, neptune-like; or 'table'
Lengths in planet radii, times in seconds unless said. Laws are closed forms; each says where it stops being true."""
import sys, os, time, ctypes as C, numpy as np, swarm as W
from dataclasses import dataclass, field
G = 6.6743e-11; MSUN = 1.98841e30; AU = 1.495979e11; YR = 3.15576e7
@dataclass
class Planet:
    """name; GM m3/s2; radius m; J2; flattening; distance and mass of the star; tilt of the spin axis to the orbit, deg."""
    name: str; gm: float; R: float; J2: float; flat: float; au: float; star: float = 1.; tilt: float = 26.7
SATURN = Planet('saturn', 3.7931e16, 60268e3, .0162907, .09796, 9.58)
@dataclass
class Ring:
    """a0, a1: inner and outer edge. tau: depth, a number or f(a). dirn +1 with the planet's spin, -1 against it. plane: 'equator', 'laplace' (settles between
    equator and orbit) or 'free' (keeps incl, deg, about the equator and turns). ecc, peri: oval. thick: half thickness of a dust ring, 0 for a thin one."""
    a0: float; a1: float; tau: object = .5; colour: tuple = (.70, .64, .55); dust: float = .02; dirn: int = 1; plane: str = 'equator'; incl: float = 0.; node: float = 0.; ecc: float = 0.; peri: float = 0.; thick: float = 0.; clump: float = 0.; seed: int = 1; n: int = 400; t: float = 0.
def laplace_radius(p):
    """Where the planet's bulge and its star pull equally hard, planet radii: r_L^5 = J2 R^2 a^3 (M / Mstar) (Tremaine, Touma & Namouni 2009). Moons inside add to J2."""
    return (p.J2 * (p.au * AU / p.R)**3 * p.gm / (G * MSUN * p.star))**.2
def laplace_tilt(p, a):
    """Angle from the equator of the plane a ring settles into, deg. Balance of the two mean pulls: sin 2i = (r/r_L)^5 / 2 sin 2(tilt - i). Obliquity under 90."""
    b = .5 * (np.asarray(a, float) / laplace_radius(p))**5; e = np.radians(p.tilt); return np.degrees(.5 * np.arctan2(b * np.sin(2 * e), 1 + b * np.cos(2 * e)))
def rate(p, a): return np.sqrt(p.gm / (a * p.R)**3)
def turning(p, a, incl=0., ecc=0.):
    """How fast the node falls back and the long axis moves on, rad/s, from the bulge (first order in J2)."""
    k = 1.5 * p.J2 * rate(p, a) / (a * (1 - ecc**2))**2; i = np.radians(incl); return -k * np.cos(i), k * (2 - 2.5 * np.sin(i)**2)
def stream_life(p, a, tau, angle=180., half=10.):
    """Mean time until a piece of one stream is hit by the other, s. tau: depth of the other stream; angle between the two orbits, deg; half: half thickness, m, used when they share a plane.
    Crossing planes: two passes an orbit, each hit with chance tau / cos(angle/2). One plane, opposite ways: always inside the other. Returns time, impact speed."""
    v = rate(p, a) * a * p.R; T = 2 * np.pi / rate(p, a); h = np.radians(angle) / 2; vr = 2 * v * np.sin(h); s = min(np.sin(np.radians(min(angle, 180 - angle))) * a * p.R / 4, 1e99); flat = angle > 179.9 or angle < .1 or s < half; t = 2 * half / max(tau * vr, 1e-300) if flat else T / (2 * -np.expm1(-tau / np.cos(h))); return t, vr
def wind_up(p, a, da, incl):
    """Time for differential turning of the node to shred a tilted ring of width da into a thick disc, s."""
    n1, n2 = turning(p, a, incl)[0], turning(p, a + da, incl)[0]; return np.pi / abs(n1 - n2)
def table(p, r):
    """Rows for swarm/wide.rs: axis, depth, colour, dust, thickness, oval, clumps."""
    a = np.linspace(r.a0, r.a1, r.n); t = np.array([r.tau(x) for x in a]) if callable(r.tau) else np.full(r.n, r.tau); e = np.radians(p.tilt)
    if r.plane == 'laplace': i = np.radians(laplace_tilt(p, a)); nd = np.zeros(r.n)
    elif r.plane == 'free': i = np.full(r.n, np.radians(r.incl)); nd = np.full(r.n, np.radians(r.node)) + turning(p, .5 * (r.a0 + r.a1), r.incl, r.ecc)[0] * r.t
    else: i = np.zeros(r.n); nd = np.zeros(r.n)
    ax = np.stack([np.sin(i) * np.cos(nd), np.sin(i) * np.sin(nd), np.cos(i)], 1); w = np.radians(r.peri) + turning(p, .5 * (r.a0 + r.a1), r.incl, r.ecc)[1] * r.t; c = np.array(r.colour); q = np.random.default_rng(r.seed); u = np.interp(a, np.linspace(r.a0, r.a1, 40), q.normal(0, .04, 40))[:, None]
    return np.column_stack([ax, t, np.clip(c + u * c, .01, .97), np.full(r.n, r.dust), np.full(r.n, r.thick), np.full(r.n, r.ecc * np.cos(w)), np.full(r.n, r.ecc * np.sin(w)), np.full(r.n, r.clump)])
def bands(a0, a1, base, seed, gaps=(), rough=.5):
    """Depth against radius: ringlets at every scale (seeded), soft ends, clean gaps."""
    import ringmodel as RM; x = np.linspace(a0, a1, 4000); y = base * np.exp(rough * RM.noise(x - a0, (a1 - a0) / 9, seed, 7, .72)); e = .012 * (a1 - a0); y *= RM.step(x, a0 + 3 * e, e) * RM.step(-x, -a1 + 3 * e, e)
    for g0, g1 in gaps: y *= 1 - .995 * RM.step(x, g0, .002) * RM.step(-x, -g1, .002)
    return lambda a: float(np.interp(a, x, y))
def norm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def orbit_axis(p): e = np.radians(p.tilt); return np.array([np.sin(e), 0, np.cos(e)])
def camera(eye, look, fov, roll=0.):
    F = norm(np.asarray(look, float) - eye); R = norm(np.cross(F, [0, 0, 1.])); U = np.cross(R, F); c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); return np.array([*eye, *F, *(c * R + s * U), *(-s * R + c * U), np.tan(np.radians(fov) / 2)], float)
def draw(p, rings, cam, suns, w, h, ss=3, back=None, t=0.):
    """suns: list of (direction, angular radius, rgb). Any number."""
    W.LIB.rings_wide.restype = None; T = [table(p, r) for r in rings]; tab = np.concatenate([x.ravel() for x in T]); hd = np.array([[r.a0, (r.a1 - r.a0) / (r.n - 1), r.n, r.dirn, r.seed, 1.] for r in rings], float); su = np.array([[*norm(d), a, *c] for d, a, c in suns], float); o = np.zeros((h, w, 4), np.float32); b = np.zeros((h, w, 3), np.float32) if back is None else np.ascontiguousarray(back, np.float32); P, d, f = W.P, W.dbl, W.flt
    W.LIB.rings_wide(P(hd, d), P(tab, d), C.c_int64(len(rings)), P(cam, d), P(su, d), C.c_int64(len(su)), d(1 / (1 - p.flat)), d(t), C.c_int64(w), C.c_int64(h), C.c_int64(ss), P(b, f), P(o, f)); return o[..., :3], o[..., 3]
def debris(p, src, n, t, cam, sun, w, h, area, damp=0., seed=1):
    """src: rows of 14 (see wide.rs), speeds and times in units of the circular orbit at one radius."""
    W.LIB.rings_debris.restype = None; s = np.array(src, float); su = np.array([*norm(sun[0]), sun[1], *sun[2]], float); o = np.zeros((h, w, 4), np.float32); e = np.zeros(6); P, d, f = W.P, W.dbl, W.flt; W.LIB.rings_debris(P(s, d), C.c_int64(len(s)), C.c_int64(n), d(t), d(p.J2), P(cam, d), P(su, d), d(1 / (1 - p.flat)), C.c_int64(w), C.c_int64(h), d(area), d(damp), C.c_int64(seed), P(o, f), P(e, d)); return o, e
def planet_picture(cam, fov, sun, theta, w, h, gain, roll=0.):
    """The globe alone (its weather from views.py), its mask, and a View for stars and glare."""
    import scene as S, views as VW, ringmodel as RM, copy; from swarmviews import rgb
    s = copy.deepcopy(RM.saturn()); 
    for q in s.sheets: q.tau[:] = np.where(q.tau > 0, 1.1e-3, 0.)      # too thin to see, so the globe comes out bare
    v = S.View(eye=cam[:3], look=cam[:3] + cam[3:6], fov=fov, sun=norm(sun), theta=theta, w=w, h=h, ss=3, up=tuple(cam[9:12])); M, TB = VW.planet('saturn'); L, cov = S.render(v, M, TB, s, VW.FLAT['saturn'], VW.HS['saturn'], hide=True, gain=gain); return np.maximum(rgb(L), 0), cov, v
def finish(fn, L, cov, v, ev, au, stars=25.): import swarmviews as SV; SV.finish(fn, SV.toxyz(np.maximum(L, 0)).astype(np.float32), cov, v, ev, stars=stars, au=au)
GOLD, BLUE = (1.17, 1.17, .89), (.80, .92, .98)
WARM = Planet('warm', 3.7931e16, 60268e3, .0162907, .09796, .15, 1., 48.)
def scene(name, out, w, t=0., save=True, ss=3):
    h = w * 5 // 8 // 2 * 2; rock = (.36, .29, .215)
    if name == 'retro-warped':
        # all of it runs against the planet's spin. Inner part held to the equator by the bulge; the outer edge leans to the orbit's plane, pulled by the near star
        p = WARM; rg = [Ring(1.38, 2.35, bands(1.38, 2.35, .9, 3, ((1.83, 1.86),)), rock, .03, -1, 'laplace', clump=.12, seed=3), Ring(2.42, 5.3, bands(2.42, 5.3, .42, 5, ((3.02, 3.08), (4.3, 4.34)), .55), (.42, .345, .26), .10, -1, 'laplace', clump=.30, seed=4)]; e = np.radians(p.tilt); q = np.radians(-58.); s = np.array([np.sin(q) * np.cos(e), np.cos(q), -np.sin(q) * np.sin(e)]); eye = norm([.42, .80, .40]) * 23; fov, look, gain, ev, rad = 28., (0, 0, .1), BLUE, 1.5, .00465 / p.au
    elif name == 'two-ways':
        p = SATURN; rg = [Ring(1.45, 1.92, bands(1.45, 1.92, .16, 7), (.62, .58, .52), .25, 1, 'equator', clump=.75, seed=7), Ring(2.5, 2.95, bands(2.5, 2.95, .12, 9), (.50, .40, .30), .3, -1, 'free', incl=31., node=-70., ecc=.10, peri=30., clump=.85, seed=9, t=t)]; s = norm([-.20, .85, .42]); eye = norm([.60, .60, .36]) * 17; fov, look, gain, ev, rad = 24., (0, 0, 0), GOLD, 1.7, 4.9e-4
    elif name == 'neptune-like':
        p = SATURN; rg = [Ring(2.0, 2.05, .02, (.06, .06, .06), .4, 1)]; s = norm([1, .3, .3]); eye = np.array([10., 5, 4]); fov, look, gain, ev, rad = 26., (0, 0, 0), GOLD, 1.5, 4.9e-4
    cam = camera(eye, look, fov); back, cov, v = planet_picture(cam, fov, s, rad, w, h, gain); L, op = draw(p, rg, cam, [(s, rad, (1, 1, 1))], w, h, ss, back, t); cov = cov * op
    if save: finish(f'{out}/{name}.png', L, cov, v, ev, p.au)
    return L, cov, v, rg, p, cam, s, rad, ev
def debris_scene(name, out, w, orbits=None, n=60_000_000, fn=None, back=None):
    """young-debris: a moon broke up `orbits` turns ago. dense-cross: a dense ring met by a second one running the other way, days after it began."""
    h = w * 5 // 8 // 2 * 2; p = SATURN; s = norm([-.60, .62, .32]); eye = norm([.62, .50, .42]) * 15.5; fov = 27.; cam = camera(eye, (0, 0, -.05), fov); rad = 4.9e-4; back = back or planet_picture(cam, fov, s, rad, w, h, GOLD); L, cov, v = back; a = 2.02; vc = a**-.5; ph = 2.1; T = 2 * np.pi * a**1.5
    pos, vel = np.array([a * np.cos(ph), a * np.sin(ph), 0]), vc * np.array([-np.sin(ph), np.cos(ph), 0]); inc = np.radians(4.); vel = vel * np.cos(inc) + np.array([0, 0, vc * np.sin(inc)])
    if name == 'young-debris': o = 9. if orbits is None else orbits; src = [[*pos, *vel, .020, .55, .004, 0, 0, 0, .35, 0], [*pos, *(vel * 1.012), .006, .30, .003, 0, 0, 0, .15, 0], [*pos, *(vel * .985), .010, .15, .003, .0, 0, 0, .5, 0]]; t, area, damp = o * T, 5.0, .0006
    rg = []
    if name == 'dense-cross':
        # ring 1 runs with the spin in the equator; ring 2 comes in tilted 150 degrees, so nearly head on. Shown `age` after the second one arrived
        age = 5. * 3600 if orbits is None else orbits; life, vr = stream_life(p, 1.85, .8, 150., 5.); left = np.exp(-age / life); u = 1 / rate(p, 1.); t, area, damp = age / u, 5., 0.; src = []; print(f'age {age / 3600:.1f} h, life {life / 3600:.1f} h, left {left:.2f}, impact {vr / 1e3:.0f} km/s'); rg = [Ring(1.55, 2.15, bands(1.55, 2.15, .9 * left, 3, ((1.83, 1.85),)), (.66, .61, .53), .05, 1, 'equator', clump=.10, seed=3), Ring(1.55, 2.15, bands(1.55, 2.15, .8 * left, 5), (.62, .56, .47), .05, -1, 'free', incl=30., node=100., clump=.10, seed=5)]; i2 = np.radians(150.); nd = np.radians(100.)
        for r in np.linspace(1.57, 2.13, 90):
            for sg in (1, -1):
                x = sg * r * np.array([np.cos(nd), np.sin(nd), 0]); v1 = np.cross([0, 0, 1.], x) / r**1.5; n2 = np.array([np.sin(np.radians(30)) * np.sin(nd), -np.sin(np.radians(30)) * np.cos(nd), np.cos(np.radians(30))]); v2 = -np.cross(n2, x) / r**1.5; src += [[*x, *(.5 * (v1 + v2)), .16, 1 / 180, .012, 0, t, 0, .8, .12]]
        L, op = draw(p, rg, cam, [(s, rad, (1, 1, 1))], w, h, 3, L); cov = cov * op
    D, el = debris(p, src, n, t, cam, (s, rad, (1, 1, 1)), w, h, area, damp); tau = D[..., 3]; k = np.where(tau > 1e-6, -np.expm1(-tau) / np.maximum(tau, 1e-6), 1.)[..., None]; I = L * np.exp(-tau)[..., None] + D[..., :3] * k * (1 + .5 * tau[..., None] / (1 + tau[..., None])); finish(fn or f'{out}/{name}.png', I, cov * np.exp(-tau), v, 1.7, p.au); print(name, 'mean orbit', el.round(3), flush=True); return back
def tables():
    p = SATURN; print(f'Laplace radius: Saturn {laplace_radius(p):.0f} radii without its moons; warm planet at .15 au {laplace_radius(WARM):.2f}'); print('tilt of a warped ring on the warm planet', {a: float(laplace_tilt(WARM, a).round(1)) for a in (1.5, 2., 2.5, 3., 4., 5.)})
    ph = Planet('s', 3.7931e16, 60268e3, .0162907, .098, 9.58); P = 2 * np.pi / rate(ph, 200.); print(f'Phoebe ring, 200 radii: orbit {P / YR:.2f} yr')
    for n, a, tau, ang, half in (('dense, one plane', 2., 1., 180, 5.), ('A-ring depth, one plane', 2., .1, 180, 10.), ('thin, one plane, 1 km', 2., 1e-3, 180, 1e3), ('dust, one plane, 1000 km', 2., 1e-6, 180, 1e6), ('dense, crossing at 30 deg', 2., 1., 30, 5.), ('two-ways picture, 149 deg', 2.5, 1.3e-2, 149, 5e3), ('dust, crossing at 60 deg', 2., 1e-6, 60, 1e6), ('Phoebe ring crossed by with-spin moons dust', 200., 2e-8, 126, 1e9)): t, vr = stream_life(p, a, tau, ang, half); print(f'{n:45s} tau {tau:7.0e}  life {t:9.3g} s = {t / 86400:9.3g} d = {t / YR:9.3g} yr   impact {vr / 1e3:.1f} km/s')
    print('node turns once in', {a: f'{abs(2 * np.pi / turning(p, a, 30.)[0]) / 86400:.0f} d' for a in (1.5, 2., 2.7, 4.)}, '  tilted ring .4 R wide at 2.7 shreds in', f'{wind_up(p, 2.5, .45, 31.) / 86400:.0f} d')
if __name__ == '__main__':
    if sys.argv[1] == 'table': tables(); sys.exit()
    o, w = sys.argv[1], int(sys.argv[2]); os.makedirs(o, exist_ok=True)
    for n in sys.argv[3:]: t0 = time.time(); (debris_scene if n in ('young-debris', 'dense-cross') else scene)(n, o, w); print(n, f'{time.time() - t0:.0f} s', flush=True)
