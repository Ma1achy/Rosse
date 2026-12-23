"""Every finished picture: python3 views.py OUTDIR WIDTH name [name ...]. Linear light goes beside each PNG as .npy."""
import sys, time, os, numpy as np
import globe as GL, giants as G, scene as S, ringmodel as RM, develop as DV, saturnmap as SM
from scene import Moon, View, sun_at
AU = dict(saturn=9.58, uranus=19.2, neptune=30.1); FLAT = dict(saturn=.09796, uranus=.0229, neptune=.0171); HS = dict(saturn=59.5 / 60268, uranus=27.7 / 25559, neptune=20. / 24764); TOUCH = dict(saturn=SM.saturn, uranus=SM.uranus, neptune=SM.neptune); NY = {k: int(os.environ.get('ROSSE_NY', n)) for k, n in dict(saturn=2048, uranus=1536, neptune=2048).items()}
# last small steps of colour, on top of the solved columns, to the measured albedos in planet-giants.md (B, V, R)
GAIN = dict(saturn=(1.17, 1.17, .89), uranus=(1.0, 1.04, 1.02), neptune=(.96, 1.0, 1.06))
CAST = dict(saturn=0., uranus=0., neptune=.0024)                          # 60 km from white cloud to deck on Neptune (PRIOR: 50-75)
ICY, TITAN, DARK = (.62, .70, .74, .76), (.06, .17, .30, .34), (.10, .11, .12, .13)
_M = {}
def planet(kind, ny=None):
    if kind not in _M: _M[kind] = (GL.bake(kind, ny or NY[kind], touch=TOUCH[kind], tag=dict(neptune='-t6').get(kind, '-t4')), GL.light(kind))
    return _M[kind]
def caster(lat, lon, sun, r, albedo, flat=.098, seed=3):
    """A moon in the ring plane whose shadow falls on the globe at lat, lon."""
    X = sun_at(lat, lon) * np.array([1, 1, 1 - flat]); t = -X[2] / sun[2]; assert t > 0, 'wrong side'; p = X + t * sun; return Moon(tuple(p), r, albedo, seed)
def ring_moon(r, lon, R, albedo, seed): a = np.radians(lon); return Moon((r * np.cos(a), r * np.sin(a), 0.), R, albedo, seed)
s1, s2 = sun_at(24, 72), sun_at(12, 95)
MO = np.array([4.89 * np.cos(np.radians(52)), 4.89 * np.sin(np.radians(52)), 0.])
V = {
 'saturn-lit': dict(kind='saturn', eye=(20, 25, 14.), fov=20.5, sun=s1, look=(0, 0, -.06), ev=1.25, moons=[ring_moon(4.89, 2, .0088, ICY, 3), ring_moon(3.08, 62, .0033, ICY, 4), ring_moon(3.95, 176, .0042, ICY, 5)]),
 'saturn-unlit': dict(kind='saturn', eye=(-17, 25, 14.), fov=20.5, sun=sun_at(16, 78), look=(0, 0, .1), ev=1.45, moons=[ring_moon(4.89, 50, .0088, ICY, 3), ring_moon(3.95, -4, .0042, ICY, 5)]),
 'saturn-edge': dict(kind='saturn', eye=(1.1, 20, 15.), fov=19.5, sun=sun_at(-17, 52), look=(0, 0, .0), ev=1.25, roll=8, moons=[ring_moon(4.89, 58, .0088, ICY, 3), ring_moon(3.95, -14, .0042, ICY, 5), ring_moon(3.08, 85, .0033, ICY, 6), caster(24, 44, sun_at(-17, 52), .0093, ICY)]),
 'saturn-backlit': dict(kind='saturn', eye=(-11.8, 180.7, 34.), fov=14.5, sun=sun_at(11, 0), look=(0, 0, 0), ev=10., ss=5, moons=[ring_moon(3.95, 116, .0042, ICY, 5)], scatter=.02),
 'saturn-crescent': dict(kind='saturn', eye=(13, -52, 12.5), fov=23, sun=sun_at(20, 76), look=(0, 0, 0), ev=3.4, moons=[ring_moon(6.26, -36, .0093, ICY, 7)]),
 'saturn-moon': dict(kind='saturn', eye=(0, 0, 0), at=MO + .115 * sun_at(4.5, 64), look=tuple(MO + np.array([-.0075, .0, .0035])), fov=33, sun=sun_at(-13, 88), ev=1.3, moons=[Moon(tuple(MO), .0088, ICY, 9), caster(17, 62, sun_at(-13, 88), .0066, ICY), ring_moon(3.95, 238, .0042, ICY, 5)]),
 'saturn-pole': dict(kind='saturn', eye=(68, 30, 13.), fov=22, sun=sun_at(26, 78), look=(0, 0, 0), ev=1.3),
 'saturn-bands': dict(kind='saturn', eye=(-9, 30, 6.), fov=17, sun=sun_at(21, 62), look=(.62, .36, -.42), ev=1.25),
 'rings-close': dict(kind='saturn', eye=(28, -20, 5.2), fov=13, sun=sun_at(24, 30), look=(1.3, 1.42, 0), ev=1.4, roll=-24),
 'rings-close-unlit': dict(kind='saturn', eye=(-28, -20, 5.2), fov=13, sun=sun_at(24, 30), look=(1.3, 1.42, 0), ev=3.2, roll=24),
 'uranus': dict(kind='uranus', eye=(17, 20, 14.), fov=18.5, sun=sun_at(31, 47), look=(0, 0, 0), ev=1.22, roll=97, moons=[ring_moon(3.36, 92, .0031, DARK, 3), ring_moon(2.59, 70, .0032, DARK, 6), ring_moon(5.08, 0, .0227, (.22, .24, .26, .27), 4)]),
 'uranus-crescent': dict(kind='uranus', eye=(-21, 163, 13.), fov=20, sun=sun_at(30, 20), look=(0, 0, 0), ev=3.2, roll=97, scatter=.014),
 'uranus-close': dict(kind='uranus', eye=(11, 28, 3.7), fov=27, sun=sun_at(29, 62), look=(.62, .42, -.22), ev=1.2, roll=72),
 'neptune': dict(kind='neptune', eye=(-16, -12, 14.), fov=16., sun=sun_at(-26, 12), look=(0, 0, 0), ev=1.05, roll=-26, moons=[caster(34, 5, sun_at(-26, 12), .0045, DARK, .017)]),
 'neptune-arcs': dict(kind='neptune', eye=(17, 180, 15.), fov=22, sun=sun_at(-22, 338), look=(0, 0, 0), ev=45., roll=-20, scatter=.012),
 'neptune-close': dict(kind='neptune', eye=(-24, -28, 4.2), fov=17, sun=sun_at(-26, 20), look=(.75, -.47, -.42), ev=1.1, roll=-24),
}
def go(name, out, w):
    v = dict(V[name]); k = v['kind']; t = time.time(); M, TB = planet(k, v.get('ny')); t1 = time.time(); la, lo, d = v['eye']; h = w * 5 // 8 // 2 * 2
    sysm = getattr(RM, k)(); c = View(eye=v.get('at', sun_at(la, lo) * d), look=v['look'], fov=v['fov'], sun=v['sun'], theta=S.RS / AU[k], w=w, h=h, ss=v.get('ss', 3), roll=np.radians(v.get('roll', 0)))
    L, cov = S.render(c, M, TB, sysm, FLAT[k], HS[k], moons=v.get('moons', ()), gain=GAIN[k], cast=CAST[k], relief=v.get('relief', .8)); finish(name, out, L, cov, c, AU[k], v['ev'], v.get('scatter', .012), sat=dict(neptune=.74, uranus=.88).get(k, 1.)); print(f'{name}: maps {t1 - t:.0f} s, picture {time.time() - t1:.0f} s', flush=True)
def finish(name, out, L, cov, c, au, ev, scatter=.012, stars=40., star=None, sat=1.):
    """stars: how many times longer the sky is exposed than the planet (1 = one honest exposure)."""
    if star is not None: from globe import xyz, LAM; L = L + DV.star_disc(c, c.sun, c.theta) * cov[..., None] * xyz(np.interp(LAM, [.4, .5, .6, .7], star))
    np.save(f'{out}/{name}.npy', L.astype(np.float32)); sky = DV.stars(c) * cov[..., None] * stars; DV.save(f'{out}/{name}.png', DV.picture(L, cov, c, au, ev, scatter, sky=False, extra=sky, sat=sat)[0])
if __name__ == '__main__':
    o, w = sys.argv[1], int(sys.argv[2])
    for n in sys.argv[3:]: go(n, o, w)
