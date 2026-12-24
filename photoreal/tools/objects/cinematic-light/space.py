"""Relit ringed planet, by ../ringed-giants: python3 space.py OUT WIDTH name [key=value ...]   Light in true units (cd/m2) with the stars at their own brightness, so they show only as far as the exposure lets them."""
import sys, os, time, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); import importlib.util as U
def take(n, p): s = U.spec_from_file_location(n, p); m = U.module_from_spec(s); s.loader.exec_module(m); return m
new = take('cinedev', HERE + '/develop.py'); sys.path[:0] = [HERE + '/../ringed-giants', HERE + '/../planet-giants', HERE + '/../planet-atmospheres']
import views as V, scene as S, ringmodel as RM, develop as DV
from globe import screen
ICY = V.ICY
SHOTS = {
 # a thin crescent of planet; the rings cross it as a bright line and lay their shadow in bands on what is lit
 'ring-crescent': dict(kind='saturn', eye=(4.5, -58, 7.6), fov=34, sun=S.sun_at(19, 78), look=(.12, .30, -.05), roll=-17, moons=[V.ring_moon(3.95, -28, .0042, ICY, 5), V.ring_moon(3.08, 170, .0033, ICY, 6)], film=dict(zone=-.3)),
}
def draw(name, out, w, **o):
    v = dict(SHOTS[name]); film = v.pop('film'); v.update(o); k = v['kind']; h = w * 5 // 8 // 2 * 2; M, T = V.planet(k); la, lo, d = v['eye']
    c = S.View(eye=S.sun_at(la, lo) * d, look=v['look'], fov=v['fov'], sun=v['sun'], theta=S.RS / V.AU[k], w=w, h=h, ss=3, roll=np.radians(v['roll'])); L, cov = S.render(c, M, T, getattr(RM, k)(), V.FLAT[k], V.HS[k], moons=v.get('moons', ()), gain=V.GAIN[k], cast=V.CAST[k], relief=.8)
    light = screen(L) * DV.SUNLUX / V.AU[k] ** 2 / np.pi + DV.stars(c) * cov[..., None]; np.save(f'{out}/{name}.npy', light.astype(np.float32)); r = new.develop(light, new.Film(white='space', **film), spots=False); Image.fromarray(r).save(f'{out}/{name}.png'); print(name, new.develop.gain, new.spread(r))
if __name__ == '__main__':
    o = {}
    for a in sys.argv[4:]: n, x = a.split('='); x = [float(q) for q in x.split(',')]; o[n] = S.sun_at(*x) if n == 'sun' else tuple(x) if len(x) > 1 else x[0]
    t = time.time(); draw(sys.argv[3], sys.argv[1], int(sys.argv[2]), **o); print(f'{time.time() - t:.0f} s')
