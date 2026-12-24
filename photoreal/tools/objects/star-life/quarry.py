"""python quarry.py orbit|inside|heat width: the quarry world. Numbers of the crowd come from the record of rules.ts, not from here."""
import sys, time; from trace import *; from trace import D
from scenes_cell import note
import infected as I
SO = os.path.join(HERE, '_life_quarry.so')
if not os.path.exists(SO) or os.path.getmtime(os.path.join(HERE, 'quarry.cpp')) > os.path.getmtime(SO): subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', '-o', SO, os.path.join(HERE, 'quarry.cpp')], check=True)
Q = ct.CDLL(SO)
class CWind(ct.Structure): _fields_ = [(k, f32) for k in 'spin shear pole days spot blur'.split()] + [('seed', ct.c_uint32), ('t', f32)]
class CIn(ct.Structure): _fields_ = [('sun', f32 * 3)] + [(k, f32) for k in 'k0 Hh swarm top low'.split()] + [('seed', ct.c_uint32), ('t', f32), ('steps', ct.c_int), ('lsteps', ct.c_int), ('sunI', f32)]
SIG, STAY, RP = np.pi * 25e-12, 9., 6.052e6
CLEAN = np.array([.035, .060, .125])                         # square root of what the clean cloud keeps from each scattering, red to blue, so that the disc comes out near .85, .78, .60 (Venus is yellow-white, dark in the violet; PRIOR)
def column(p, land, t=0., seed=4, stay=STAY):
    """Cells above each place over the ball's mean. Wind as at Venus' cloud tops: once round in 4.4 days, a slow drift to the poles (about 8 m/s; PRIOR)."""
    w = CWind(1 / 4.4, .35, .11, stay, .24, .085, seed, t)
    def f(x): a = F(x); o = np.zeros(len(a[0]), np.float32); Q.crowd(ct.byref(w), F(land)[1], len(o), a[1], o.ctypes.data_as(fp)); return o
    return f(p) / f(I.ball(20000)).mean()
def depth(rec): return rec['arc']['out'] * STAY * 86400 * SIG / (4 * np.pi * RP**2)
def orbit(rec, z, sun=(-.72, -.60, .16), land=(-.60, -.76, .02), eye=(0, -1, .10), fov=26, ss=2, t=0., band='eye'):
    e = unit(np.array(eye, float)) * 5.2; c = Cam(e, (0, 0, 0), fov, z * ss, z * ss); y, x = np.mgrid[:c.h, :c.w]; fw, r, u = np.array(c.v[3:6], float), np.array(c.v[6:9], float), np.array(c.v[9:12], float); d = unit(fw + ((x + .5 - c.w / 2) * c.pix)[..., None] * r - ((y + .5 - c.h / 2) * c.pix)[..., None] * u); b = d @ e; q = b * b - (e @ e - 1); on = q > 0; p = e + d[on] * (-b[on] - np.sqrt(q[on]))[:, None]; mu = -np.sum(p * d[on], 1); m0 = p @ unit(np.array(sun, float)); tau = depth(rec) * column(p, land, t) if rec['cover'] > 1e-12 else np.zeros(len(p)); im = np.zeros((c.h, c.w, 3))
    if band == 'eye': o = np.zeros((len(p), 3), np.float32); Q.cloud_light(len(p), F(mu)[1], F(sm(-.05, .25, m0) * np.maximum(m0, .012))[1], F(tau)[1], F(CLEAN)[1], f32(4.), f32(.035), o.ctypes.data_as(fp)); im[on] = o * rec['L']
    else:
        from arc import planck
        lam = 9e-6; Tc = 235 - 12 * np.abs(p[:, 2])**4; k = 1 - np.exp(-tau / np.maximum(mu, .1)); im[on] = (planck(lam, Tc) * (.55 + .45 * mu) * (1 - k) + k * planck(lam, 370.))[:, None]
    return im.reshape(z, ss, z, ss, 3).mean((1, 3)), c, tau
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
if __name__ == '__main__':
    what, w = sys.argv[1], int(sys.argv[2]); T = time.time()
    if what == 'orbit':
        z = w // 4; top, low = [], []
        for r in I.records(years=['0', 'early:0.0004', 'early:0.012', 'bloom:0.36']):
            im, c, tau = orbit(r, z); print(r['stage'], r['cover'], 'mean depth', depth(r)); a = D.develop(im, 1.75, 1., c.deg * .5, .7, 1.15); n = f"star's cover {max(r['cover'], 0) * 100 if r['cover'] > 1e-9 else 0:.2g} %\nmean depth of the crowd {depth(r) if r['cover'] > 1e-9 else 0:.1f}"; top.append(note(a, None, None, 1, n, 1.9))
            h, c, _ = orbit(r, z, band='heat'); from arc import planck; low.append(note(D.film(D.glare(h / planck(9e-6, 370.) * np.array([1, .47, .16]) * .55, c.deg * .5, .5)), None, None, 1, 'FALSE COLOUR, 9 µm heat' if len(low) == 0 else '', 1.9))
        D.save(OUT + '/quarry-orbit.png', np.concatenate([np.concatenate(top, 1), np.concatenate(low, 1)]))
    if what == 'one': r = I.records(years=['early:0.0012'])[0]; im, c, tau = orbit(r, w, fov=25.5); np.save(OUT + '/quarry-one.npy', im); D.save(OUT + '/quarry-one.png', D.develop(im, 1.75, 1., c.deg * .5, .8, 1.2))
    if what == 'inside':
        ss = int(sys.argv[3]) if len(sys.argv) > 3 else 1; c = Cam((0, 0, 1.2), (3.2, 10, 1.9), 62, w * ss, w * 5 // 8 * ss); i = CIn((f32 * 3)(*unit(np.array([5.2, 10, 3.1]))), .030, 5.2, 5., .80, .20, 6, 0., 150, 8, 3.4); o = np.zeros((c.h, c.w, 3), np.float32); Q.inside(c.v.ctypes.data_as(fp), c.w, c.h, ct.byref(i), o.ctypes.data_as(fp)); o = o.reshape(w * 5 // 8, ss, w, ss, 3).mean((1, 3)); c.deg *= ss; np.save(OUT + '/quarry-inside.npy', o); print(np.percentile(o[..., 1], [1, 50, 99, 100])); D.save(OUT + '/quarry-inside.png', D.develop(o, 1.55, D.meter(o, .08), c.deg * .5, .8, 1.1, fill=True))
    print(what, time.time() - T)
