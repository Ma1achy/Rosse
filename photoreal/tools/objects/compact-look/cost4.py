"""Error against cost: `python cost4.py star|disc|fire|web|shell`. Each line is one setting: work a pixel, and its difference from the reference in the finished print (mean, and 99th percentile, in % of full scale).
CW = width. Work is counted (steps, points), so it carries over to a GPU; seconds are this machine's and do not. The first line of the marched objects is the reference drawn with other random offsets: differences below it are noise."""
import os, sys, warnings; warnings.filterwarnings('ignore')
os.environ['W'] = os.environ.get('CW', '640'); os.environ['SPP'] = '2'
from star3 import *
import web as WB
from scenes3 import VIEWS3, DAY


def curve(name, runs):
    ref = None; print('#', name, flush=True)
    for label, f in runs:
        t = time.time(); im, work = f(); s = time.time() - t; ref = im if ref is None else ref; d = np.abs(im - ref).mean(-1); print('%-34s %-38s mean %.3f%%  99th %.2f%%  %.1f s' % (label, work, 100 * d.mean(), 100 * np.quantile(d, .99), s), flush=True)


def binary(name, **k):
    s, c, wt, stops, _ = VIEWS3[name]; s = s(**k.pop('make', {})); c = c(); w = light(EYE, wt)[1]
    def go(rows=None, shift=0., **p):
        if rows: s.skin = None; s._skin = lambda nv=1024: System._skin(s, rows)
        if shift: c.eye = c.eye + shift * c.f      # other random numbers along every ray
        s.set(**p); im = s.render(c, 2, None, 0.); return show3(im, w, stops, DAY, c, 0), 'steps %.0f, in gas %.0f' % s.steps
    return go


def star(): g = binary('nova_star', make=dict(tau=0., st_tau=0., spray=0., wind=0.)); curve('companion: map size (direct = every pole and octave each pixel)', [('direct', lambda: g(skin=1.))] + [('map %d x %d, %.1f MB' % (2 * n, n, 2 * n * n * 4 / 2**20), lambda n=n: g(rows=n, skin=2.)) for n in (2048, 1024, 512, 256)])
def disc():
    g = binary('nova_near'); base = dict(step_k=1., levels=3., wind=.006); curve('disc and stream', [('step x0.5 (reference)', lambda: g(**{**base, 'step_k': .5})), ('default', lambda: g(**base)), ('step x1.7', lambda: g(**{**base, 'step_k': 1.7})), ('step x2.5', lambda: g(**{**base, 'step_k': 2.5})), ('step x2.5, no wind', lambda: g(**{**base, 'step_k': 2.5, 'wind': 0.})), ('the same, two sizes of eddy', lambda: g(**{**base, 'step_k': 2.5, 'wind': 0., 'levels': 2.}))])
def fire_():
    c = cam(polar(9.5, 72, 100), 62, target=(0, 0, .15)); w = light(HARD, 1.0e8)[1]
    def go(bake=(0, 0, 0), **k): S3.bake_load(*bake); s = fire(**k); im = s.render(c, HARD, 0., 2, stars=False); S3.bake_load(0, 0, 0); return show3(im, w, 2.9, None, c, 0), 'steps %.0f' % s.steps[0]
    m = (512, 256, 24); curve('fireball', [('step x0.6 (reference)', lambda: go(fstep=.6)), ('step x1, noise', lambda: go()), ('step x1, volume 512x256x24, 6 MB', lambda: go(m)), ('step x1, volume 256x128x16, 1 MB', lambda: go((256, 128, 16))), ('step x1.7, volume', lambda: go(m, fstep=1.7)), ('step x2.5, volume', lambda: go(m, fstep=2.5)), ('step x1.7, volume, no halo', lambda: go(m, fstep=1.7, halo=0., rmed=6.))])
def web_():
    for name, eye, fov in (('far', VIEW_ * 4.2, 43.), ('at a tenth of the width', VIEW_ * 42, 43.)):
        c = at_(eye, fov=fov); p = WB.crab_points().copy(); gs = WB.glow_scale(); p[:, 4:7] *= WB.LINES / (1 - WB.LINES) * gs; p[:, 7] *= WB.DUST; G = WB.glow_of(torus=2.4, skin=.22); K = (1 - WB.LINES) / gs * WB.L_NEB * 1e-7 * WB.KCD / (4 * np.pi) / (WB.R_NEB / 100)**2; d = np.linalg.norm(c.eye)
        def go(q, sl=32, half=2): im = WB.draw(c, G, q, sl, half) * K; return show3(im, WB.SB_NEB, .6, None, c, 0), '%.2fM points, %d slices, %.1f glow steps' % (len(q) / 1e6, sl, WB.draw.steps[0])
        L = lambda t: WB.level(p, 'cost', d, c.pix, t); curve('nebula, ' + name, [('all points (reference)', lambda: go(p)), ('merged to 1 pixel', lambda: go(L(1.1))), ('merged to 2 pixels', lambda: go(L(2.2))), ('merged to 4 pixels', lambda: go(L(4.4))), ('all, 16 slices', lambda: go(p, 16)), ('all, 8 slices', lambda: go(p, 8)), ('2 pixels, 12 slices, glow 1/4', lambda: go(L(2.2), 12, 4)), ('4 pixels, 8 slices, glow 1/8', lambda: go(L(4.4), 8, 8))])
def shell():
    c = at_(LK.unit(np.array([-.8, -1., .30])) * 4.6, fov=49.); p = WB.nova_points(); G = WB.glow_of(fill=0., torus=0., skin=0.)
    def go(q): return show3(WB.draw(c, G, q, 4, rad=1.4) * .020, .012, .9, None, c, 0), '%.2fM points' % (len(q) / 1e6)
    L = lambda t: WB.level(p, 'shell', 4.6, c.pix, t); curve('nova shell', [('all points (reference)', lambda: go(p)), ('merged to 1 pixel', lambda: go(L(1.1))), ('merged to 2 pixels', lambda: go(L(2.2))), ('merged to 4 pixels', lambda: go(L(4.4)))])


VIEW_, at_ = WB.VIEW, WB.at
if __name__ == '__main__':
    for n in sys.argv[1:] or ('star', 'disc', 'fire', 'web', 'shell'): dict(star=star, disc=disc, fire=fire_, web=web_, shell=shell)[n]()
