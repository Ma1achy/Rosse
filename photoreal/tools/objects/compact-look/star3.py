"""Neutron stars, third pass: a smooth star with hot caps of measured shapes, and a magnetar's fireball. Kernel: star3.cpp.
`python star3.py OUT [names]`; W, SPP as in scenes2.py."""
from star2 import *
from scenes3 import show3, film3
SN = [n.strip() for n in re.search(r'struct NS \{.*?float (.*?);', open(os.path.join(HERE, 'star3.cpp')).read(), re.S).group(1).split(',')]
class CNS(ct.Structure): _fields_ = [(n, f32) for n in SN]
class CCap(ct.Structure): _fields_ = [('at', f32 * 3), ('r', f32), ('off', f32 * 3), ('inner', f32), ('T', f32), ('edge', f32), ('grad', f32), ('pad', f32)]
S3 = build('star3'); S3.fire_size.restype = f32


def cap(colat, lon, r, T, edge=.012, grad=.25, off=None, inner=0.):
    o = sph(*off) if off else (0, 0, 0); return CCap((f32 * 3)(*sph(colat, lon)), r, (f32 * 3)(*o), inner, T, edge, grad, 0)


# PSR J0030+0451, 205 turns a second: a small round spot and a long thin crescent, both in the hemisphere turned away from us (published fit of 2019, model ST+PST).
J0030 = [cap(2.23, 2.9, .075, 1.30e6), cap(2.90, .35, .50, 1.30e6, off=(2.62, .35), inner=.545, edge=.008)]
# PSR J0740+6620, 346 turns a second: two round spots of 0.10 to 0.15 rad that are not opposite each other.
J0740 = [cap(1.35, 0., .14, 1.0e6), cap(2.05, 2.55, .14, 1.0e6)]
COOL = xray_table([(.03, .12), (.12, .5), (.5, 2.)], .085)      # far ultraviolet to X-rays: the cool star shows in red, its caps in white
HARD = xray_table([(2, 10), (10, 30), (30, 100)], 9.5)


class Star3:
    def __init__(self, caps=(), **k):
        self.N = CNS(); d = dict(M=M_, spin=0., t=0., look=R_KM / 2.99792458e5, T0=8.5e5, Teq=4.5e5, tilt=.6, tiltph=0., hr=.35, hg=.55, hb=.8, grid=0., fire=0., Lm=2.7, span=.62, fT=3.4e8, fa=2.5e5, soft=.085, beam=1., halo=.6, hw=.26, r0=6.1, r1=4.0, r2=2.8, thread=1., irr=1.1, rmed=0., wind=0., B12=500., twist=.5, fstep=1.); d.update(k)
        for n, v in d.items(): setattr(self.N, n, float(v))
        self.caps = (CCap * max(len(caps), 1))(*caps); self.nc = len(caps); self.sys = _host3(); self.pts = self._surface()

    def _surface(self, n=140):      # points on the fireball's skin, for the light it throws on the crust and the halo
        if self.N.fire <= 0: return np.zeros((1, 3), np.float32)
        t, ph0 = self.N.tilt, self.N.tiltph; m = sph(t, ph0); e = np.array([np.cos(t) * np.cos(ph0), np.cos(t) * np.sin(ph0), -np.sin(t)]); f = np.cross(m, e); g = np.random.default_rng(2); out = []
        while len(out) < n:
            ph = g.normal(0, self.N.span); L = 1 + (S3.fire_size(ct.byref(self.N), f32(ph)) - 1) * .85; mu = g.uniform(-1, 1); r = L * (1 - mu * mu)
            if r > 1.02 and L > 1.15: out.append(r * (mu * m + np.sqrt(1 - mu * mu) * (np.cos(ph) * e + np.sin(ph) * f)))
        return np.array(out, np.float32)

    def render(self, cam, tab, gain, spp=None, stars=True):
        c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, spp or SPP); im = np.zeros((cam.h, cam.w, 3), np.float32); see = np.zeros((cam.h, cam.w), np.float32); n = np.zeros(2); mp = self.sys.maps(gain, sky().gal, tab); p = arr(self.pts)
        S3.star3(ct.byref(self.N), self.caps, self.nc, ct.byref(mp), ct.byref(c), p[1], len(self.pts), im.ctypes.data_as(fp), see.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); self.steps = (n[0], 0); im = im.astype(float)
        return im + sky().project(cam, lens_images(self.N.M, np.linalg.norm(cam.eye))) / cam.pix**2 * see[..., None] * gain if stars else im

    def T(self, x): a = arr(x); o = np.zeros(len(x), np.float32); S3.caps_at(ct.byref(self.N), self.caps, self.nc, len(x), a[1], o.ctypes.data_as(fp)); return o


_h3 = []
def _host3():      # any light system: it only carries the sky and the colour table
    if not _h3: _h3.append(near_hole(star_age=3000.))
    return _h3[0]


INC = 54.       # J0030: angle between the spin axis and our direction in the same fit
def j0030(phase, c, tab, wt, gain, grid=0., **k): s = Star3(J0030, spin=205., t=phase / 205., T0=2.6e5, Teq=2.2e5, grid=grid * light(tab, wt)[1], **k); w = light(tab, wt)[1]; return s, c, s.render(c, tab, w * gain), w
def caps_mid(): return *j0030(.55, cam(polar(6.2, INC, 0), 48), COOL, 9.5e5, 3e-5), 5., 'PSR J0030+0451 from 60 km, 30-120, 120-500, 500-2000 eV as red, green, blue: a hot spot and a crescent, 1.3 million K, on a star of 0.24 million K. Both lie on the far half: bent light shows them'
def caps_grid(): return *j0030(.55, cam(polar(6.2, INC, 0), 48), COOL, 9.5e5, 3e-5, grid=.015), 5., 'The same with lines every 15 degrees drawn on the crust: three quarters of the surface is in view, the far pole included'
def caps_eye(): return *j0030(.55, cam(polar(6.2, INC, 0), 48), EYE, 3e5, 3e-6), .6, 'The same star by eye: 240 000 K, blue-white, mirror smooth. The caps are only five times brighter in visible light'
def caps_near(): return *j0030(.40, cam(polar(2.3, 146, 164), 66, target=.8 * sph(2.95, 2.86)), COOL, 9.5e5, 3e-5), 3.6, 'Over the crescent, 15 km up. No mountain could be seen: hills are centimetres high at most'
def pulse():
    """Six moments of one turn on one sheet."""
    ims = []; W, H = S2.W_ // 3, S2.W_ * 9 // 32
    for i in range(6): s, c, im, w = j0030(i / 6, Camera(polar(6.2, INC, 0), (0, 0, 0), 28, W, H), COOL, 9.5e5, 3e-5); ims.append(im)
    return s, c, np.concatenate([np.concatenate(ims[:3], 1), np.concatenate(ims[3:], 1)], 0), w, 5., 'One turn of PSR J0030+0451, 4.9 thousandths of a second, in six moments. The round spot sets for about half of it; the crescent never quite does'
def young():
    s = Star3([cap(.6, 0, .09, 1.9e6, edge=.02), cap(np.pi - .75, 2.7, .11, 1.7e6, edge=.02)], spin=11.2, t=.012, T0=9.8e5, Teq=6.4e5); c = cam(polar(6.2, 78, 38), 48); w = light(SOFT, 1.0e6)[1]
    return s, c, s.render(c, SOFT, w * 3e-5), w, 2.2, 'A young pulsar, 11 000 years old, soft X-rays: heat leaks out along the field, so the poles are warmer than the magnetic equator; two small caps are heated from outside'
def spinning():
    s = Star3([], spin=620., t=0., T0=1.45e7, Teq=1.45e7); c = cam(polar(6.2, 80, 0), 48); w = light(MID, 1.0e7)[1]; return s, c, s.render(c, MID, w * 1e-5), w, .1, 'One heat everywhere, 620 turns a second: the side that comes toward us (left) is brighter and bluer. 0.5-2, 2-5, 5-12 keV'


def fire(**k): return Star3([], **{**dict(fire=1., tilt=.35, tiltph=.9, T0=6e6, Teq=4e6, rmed=13.), **k})
def flare(): s = fire(); c = cam(polar(9.5, 72, 100), 62, target=(0, 0, .15)); w = light(HARD, 1.0e8)[1]; return s, c, s.render(c, HARD, w * 2e-6), w, 2.9, 'Tail of a magnetar giant flare: electron-positron plasma held by closed field lines, 10 keV at its skin. Haze: light scattered by electrons in the outer field, low energies farthest out. 2-10, 10-30, 30-100 keV'
def flare_near(): s = fire(); c = cam(polar(4.6, 80, 118), 62, target=(.2, .6, .1)); w = light(HARD, 1.0e8)[1]; return s, c, s.render(c, HARD, w * 2e-6), w, 1.9, 'The same from 43 km'


def fed3(rin=9., rout=34., t=0.):
    """An X-ray pulsar near its Eddington rate per pole, second look: a thin calm disc, thin curtains, and walls of light that fade at the top."""
    a = near_hole(hr=.034, levels=3, tex=.22, heat=.05, tau=60., dtex=.4, soft=1.); a.set(M=0, bh=0, rin=a.P.rd * rin / rout, lit=.5); r = np.exp(-np.arange(NR) * 13.8155 / (NR - 1)); a.Tr = 7.5e6 * (r * rout / rin)**-.75 * np.maximum(1 - .9 * np.sqrt(np.minimum(rin / rout / r, 1)), .05)**.25 * 1.35; a.set(t=t)
    th = np.pi * (np.arange(512) + .5) / 512; ph = 2 * np.pi * (np.arange(1024) + .5) / 1024; x = np.stack([np.sin(th)[:, None] * np.cos(ph), np.sin(th)[:, None] * np.sin(ph), np.broadcast_to(np.cos(th)[:, None], (512, 1024))], -1).reshape(-1, 3); m = Star3([], T0=8.5e6, Teq=6.5e6, tilt=.42).T(x).reshape(512, 1024)
    return Pulsar(m, a, tilt=.42, col_h=.26, col_w=.026, col_T=6.4e7, col_a=150., bub=.10, rin=rin, disc=rout, fun_a=95., fun_w=.040, fun_T=1.1e7, arc=.42, irr=1.4, rmed=rout * 1.35, t=t, thin=1.)
def column_near(): s = fed3(); c = cam(polar(4.0, 70, -48), 42, target=(.35, -.05, .75)); w = light(COL, 2.6e7)[1]; return s, c, s.render(c, COL, w * 1e-4), w, 1.6, 'Accretion column on a magnetic pole, 3 km high: gas falls at half the speed of light, stops, and sinks as a thin curved wall that shines through its sides. 0.5-3, 3-8, 8-30 keV'
def column_mid(): s = fed3(); c = cam(polar(27, 66, -40), 44); w = light(MID, 1.05e7)[1]; return s, c, s.render(c, MID, w * 6e-6), w, .8, 'Accreting pulsar: the field cuts the disc off and guides its gas to both poles. 0.5-2, 2-5, 5-12 keV'


ALL3 = 'column_near column_mid caps_mid caps_grid caps_eye caps_near pulse young spinning flare flare_near'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or ALL3:
        t0 = time.time(); s, c, im, w, stops, note = globals()[n](); D.save('%s/%s.png' % (o, n), show3(im, w, stops, None, c), note if S2.W_ > 1500 else None)
        if S2.W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'steps %.0f' % s.steps[0], 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
