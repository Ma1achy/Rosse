"""Cost at full size, 3024 x 1890, one ray a pixel, default against cheap: `python cost3.py OUT name`. CPU times on this machine; the counts beside them carry over to a GPU, the times do not."""
from web import *
import scenes3 as S3_, star3 as T3, web as WB
def full(c): c.pix *= c.w / 3024; c.w, c.h = 3024, 1890; return c
def by(*a): return a


def binary(n, cheap):
    s, c, wt, stops, note = S3_.VIEWS3[n]; s = s(**(dict(step_k=2.2, levels=2, wind=0., dtex=0.) if cheap else {})); w = light(EYE, wt)[1]; c = full(c()); t = time.time(); im = s.render(c, 1); return im / w * 2**stops, time.time() - t, 'steps a ray %.0f, in gas %.0f' % s.steps


def flare_(cheap):
    s = T3.fire(**(dict(rmed=8., halo=0.) if cheap else {})); s.pts = s.pts[:70] if cheap else s.pts; w = light(T3.HARD, 1.0e8)[1]; c = full(cam(polar(9.5, 72, 100), 62, target=(0, 0, .15))); t = time.time(); im = s.render(c, T3.HARD, 0., 1, stars=False); return im / w * 2**2.9, time.time() - t, 'steps a ray %.0f' % s.steps[0]


def caps_(cheap): s = T3.Star3(T3.J0030, spin=205., T0=2.6e5, Teq=2.2e5); w = light(T3.COOL, 9.5e5)[1]; c = full(cam(polar(6.2, T3.INC, 0), 48)); t = time.time(); im = s.render(c, T3.COOL, 0., 1, stars=False); return im / w * 8, time.time() - t, 'no marching'


def crab_(cheap):
    c = full(at(VIEW * 4.2, fov=43.)); p = crab_points().copy(); glow_scale(); p[:, 4:7] *= LINES / (1 - LINES) * WB._u['g']; p[:, 7] *= DUST; n = len(p)
    if cheap: p = p[::3].copy(); p[:, 4:] *= 3; p[:, 3] *= 1.25
    t = time.time(); im = draw(c, glow_of(torus=2.4, skin=.22), p, *((10, 6) if cheap else (32, 2))); return im * (1 - LINES) / WB._u['g'] * L_NEB * 1e-7 * KCD / (4 * np.pi) / (R_NEB / 100)**2 / SB_NEB, time.time() - t, 'glow steps a pixel %.1f, points %d' % (draw.steps[0], len(p))


def nova_(cheap):
    c = full(at(LK.unit(np.array([-.8, -1., .30])) * 4.6, fov=49.)); p = nova_points()
    if cheap: p = p[::3].copy(); p[:, 4:] *= 3; p[:, 3] *= 1.25
    t = time.time(); im = draw(c, glow_of(fill=0., torus=0., skin=0.), p, 4, rad=1.4) * .02 / .012; return im, time.time() - t, 'points %d' % len(p)


JOBS = dict(nova_mid=lambda k: binary('nova_mid', k), nova_near=lambda k: binary('nova_near', k), nova_star=lambda k: binary('nova_star', k), quiet_mid=lambda k: binary('quiet_mid', k), flare=flare_, caps=caps_, crab=crab_, nova_shell=nova_)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or JOBS:
        r = []
        for k in (False, True): im, t, s = JOBS[n](k); r.append(film3(im * .18)); D.save('%s/cost-%s-%s.png' % (o, n, 'cheap' if k else 'default'), r[-1]); print('%-10s %-7s %6.1f s  %s' % (n, 'cheap' if k else 'default', t, s), flush=True)
        print('%-10s mean difference %.2f%% of full scale' % (n, 100 * np.abs(r[0] - r[1]).mean()), flush=True)
