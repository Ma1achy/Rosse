"""A pulsar in its nebula, from light years down to its light cylinder in one path, and an old nova's shell. Kernels: nebula.cpp, wind.py.
`python nebula.py OUT [names]`.

Brightness is physical in both halves. Nebula: the Crab's own visible light, 1.3e36 erg/s spread over a radius of 1.7 pc. Pulsar: 6e33 erg/s of visible
light made near the light cylinder. The ratio of the two surface brightnesses is about 1e18, so one exposure cannot show both: each frame has its own."""
from star2 import *
import wind
PC = 3.0857e18; R_NEB = 1.7 * PC; R_LC = 2.998e10 * .033 / (2 * np.pi); L_NEB, L_PSR = 1.3e36, 6e33
NNAMES = 'kind thread fill torus ax ay az t seed cells shock'.split()
class CNeb(ct.Structure): _fields_ = [(n, f32) for n in NNAMES]
NLIB = build('nebula'); AXIS = LK.unit(np.array([.42, .55, .72])); TILT = 1.05
KCD = 683 * .3                                                                     # lumens per watt of starlight-like visible light (rounded)
SB_NEB = L_NEB * 1e-7 * KCD / (4 * np.pi) / (np.pi * (R_NEB / 100)**2) ; SB_STAR0 = 2.54e-6   # cd/m2; a magnitude 0 star gives 2.54e-6 lux


_vol = {}
def volume(seed, cells, shock, n=int(os.environ.get('VOL', 352)), half=1.16):
    """The still part of the nebula, made once (about 15 s) and kept on disc."""
    key = 'neb8_%g_%g_%g_%d' % (seed, cells, shock, n)
    if key not in _vol:
        f = os.path.join(HERE, '.cache', key + '.npy')
        if not os.path.exists(f): N = CNeb(); [setattr(N, a, float(b)) for a, b in dict(ax=AXIS[0], ay=AXIS[1], az=AXIS[2], seed=seed, cells=cells, shock=shock).items()]; v = np.zeros((n, n, n, 4), np.float32); NLIB.bake(ct.byref(N), n, f32(half), v.ctypes.data_as(fp)); os.makedirs(os.path.dirname(f), exist_ok=True); np.save('%s.%d.npy' % (f, os.getpid()), v); os.replace('%s.%d.npy' % (f, os.getpid()), f)
        _vol[key] = np.load(f, mmap_mode='r')
    return _vol[key], n, half


def march(cam, spp=None, **k):
    N = CNeb(); d = dict(kind=0, thread=42., fill=1.5, torus=16., ax=AXIS[0], ay=AXIS[1], az=AXIS[2], t=0., seed=1, cells=5.4, shock=.082); d.update(k)
    for n, v in d.items(): setattr(N, n, float(v))
    c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, spp or SPP); im = np.zeros((cam.h, cam.w, 3), np.float32); n = np.zeros(2); v, nv, half = volume(d['seed'], d['cells'], d['shock']) if d['kind'] == 0 else (np.zeros(4, np.float32), 1, 0.)
    NLIB.nebula(ct.byref(N), ct.byref(c), v.ctypes.data_as(fp), nv, f32(half), im.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); march.steps = n[0]; return im.astype(float)


def background(cam, gain): # stars and Milky Way in cd/m2, `gain` 1 = true
    s = System.__new__(System); im = np.zeros((cam.h, cam.w, 3)); y, x = np.mgrid[:cam.h:4, :cam.w:4]; d = cam.f + ((x + 2 - cam.w / 2) * cam.pix)[..., None] * cam.r + ((cam.h / 2 - y - 2) * cam.pix)[..., None] * cam.u; d /= np.linalg.norm(d, axis=-1, keepdims=True); o = np.zeros(3); m = np.zeros(d.shape)
    for i in range(d.shape[0]):
        for j in range(d.shape[1]): milky(*d[i, j], GAL, o); m[i, j] = o
    from scipy.ndimage import zoom; m = np.stack([zoom(m[..., c], 4, order=1, mode='nearest', grid_mode=True)[:cam.h, :cam.w] for c in range(3)], -1); return (m + sky().project(cam) / cam.pix**2) * SB_STAR0 * gain


def star_image(cam, flux_lm_sr, dist_m): # the pulsar as a point: light per pixel from its true flux
    v = -np.asarray(cam.eye, float); v /= np.linalg.norm(v); z = v @ cam.f; o = np.zeros((cam.h, cam.w, 3)); X, Y = (v @ cam.r) / z / cam.pix + cam.w / 2 - .5, cam.h / 2 - (v @ cam.u) / z / cam.pix - .5
    if z <= 0 or not (3 < X < cam.w - 4 and 3 < Y < cam.h - 4): return o
    iy, ix = np.mgrid[int(Y) - 3:int(Y) + 5, int(X) - 3:int(X) + 5]; w = np.exp(-((ix - X)**2 + (iy - Y)**2) / (2 * .6**2)); w /= w.sum(); o[iy, ix] = (w * flux_lm_sr / dist_m**2 / cam.pix**2)[..., None] * np.array([.85, 1., 1.35]); return o


VIEW = LK.unit(np.array([-.55, -.95, .38])); I_PSR = L_PSR * 1e-7 * KCD / (4 * np.pi)
_unit = {}
def neb_unit():
    """Scale so that the mean light of the whole nebula seen from outside is its true mean surface brightness."""
    if not _unit: c = Camera(VIEW * 6, fov=26, w=160, h=160); im = march(c, 1); r = c.pix * 6; _unit['k'] = SB_NEB * np.pi / ((im @ D.LUM).sum() * r * r)
    return _unit['k']


def scene(dist_cm, fov=42., t=0., turn=0., spp=None, white=None, wind_t=0.):
    """One frame of the path at `dist_cm` from the pulsar. Returns (linear light in cd/m2, camera, the brightness printed as white)."""
    ca, sa = np.cos(turn), np.sin(turn); v = np.array([ca * VIEW[0] - sa * VIEW[1], sa * VIEW[0] + ca * VIEW[1], VIEW[2]]); c = Camera(v * dist_cm / R_NEB, fov=fov, w=S2.W_, h=S2.W_ * 9 // 16); im = march(c, spp, t=t) * neb_unit(); bg = background(c, 1.); far = dist_cm / R_LC
    if far > 900: return im + bg + star_image(c, I_PSR, dist_cm / 100), c, None
    cw = Camera(v * far, fov=fov, w=c.w, h=c.h); w, see = wind.trace(cw.pack(), cw.w, cw.h, spp or SPP, float(wind_t), TILT, GAL, 0.); return w * wind_unit() + (im + bg) * see[..., None], c, None


def wind_unit():
    """cd/m2 per unit of wind.py: its emission summed over the sphere of 6 light cylinders is the pulsar's visible light."""
    if 'w' not in _unit:
        g = np.random.default_rng(1); s = 0.; n = 40000; R = 6.
        r = R * g.random(n)**(1 / 3); u = LK.unit(g.normal(size=(n, 3)))
        for a, b in zip(r, u): s += wind.plasma(*(a * b), a, 0., 0., 0., 0., TILT)[1] if a > .05 else 0.
        _unit['w'] = I_PSR / (s / n * 4 / 3 * np.pi * R**3 * (R_LC / 100)**2)
    return _unit['w']


def crab_far(): im, c, _ = scene(7.2 * PC, 48.); return None, c, im, SB_NEB, .4, 'A pulsar nebula, 950 years old, by eye: threads of thrown-off star hang inward into the blue glow of the pulsar wind'
def crab_mid(): im, c, _ = scene(1.25 * PC, 62.); return None, c, im, SB_NEB, .3, 'Inside the threads, 1 parsec from the pulsar'
def crab_torus():
    """X-rays: the threads are far too cool to shine, and the electrons that make X-rays die young, so only the inner engine shows. Exposure chosen by the picture's own brightest tenth."""
    c = Camera(VIEW * 1.45 * PC / R_NEB, fov=50., w=S2.W_, h=S2.W_ * 9 // 16); im = march(c, None, thread=0., fill=.03) * neb_unit(); w = np.quantile(im @ D.LUM, .93); s = star_image(c, 1., 1.); return None, c, im + s / max(s.max(), 1e-30) * w * 400, w, 1.1, 'The same nebula in X-rays, 1.5 parsec from the pulsar: shock ring, wisps, torus and jets. The side that flows toward us is brighter'
def crab_wind(): im, c, _ = scene(9 * R_LC, 42.); w = np.quantile(im @ D.LUM, .97); return None, c, im, w, 2.2, 'The same pulsar from nine light cylinders'
def nova_shell(): c = Camera(LK.unit(np.array([-.8, -1., .42])) * 5.0, fov=42, w=S2.W_, h=S2.W_ * 9 // 16); im = march(c, None, kind=1.) * .02 + background(c, 1.) + star_image(c, 3e30 * 1e-9, 1.) * 0; q = star_image(c, 6e-7, 1.); return None, c, im + q, .012, 2.9, 'Shell of a nova a hundred years after the blast: comet-like knots with tails pointing away from the star'


NEB = 'crab_far crab_mid crab_torus crab_wind nova_shell'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or NEB:
        t0 = time.time(); s, c, im, w, stops, note = globals()[n](); D.save('%s/%s.png' % (o, n), show(im, w, stops, None, c), note if S2.W_ > 1500 else None)
        if S2.W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'steps %.0f' % march.steps, 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
