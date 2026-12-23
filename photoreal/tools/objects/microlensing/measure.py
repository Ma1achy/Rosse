"""Numbers quoted in the document. python3 measure.py <part>"""
import sys, time, numpy as np, single, multi, view, maps, systems, galaxy as G, finder as F
from units import *


def load():
    """Finder work per star, active lenses at one instant, border losses."""
    n = 100000; st = F.star_field(1.087, -2.389, .5, n); fd = F.Field(); num = []; half = []
    fd.candidates(st, G.SUN, 0, 0); z = dict(fd.stats); fd.stats.update({k: 0 for k in fd.stats}); c = fd.candidates(st, G.SUN + G.VSUN * 5 * YR * KMS / KPC_AU, 0, 10 * YR, G.VSUN)
    print('one instant, per star:', z['raw'] / n, 'kept', z['kept'] / n, '| 10 yr:', fd.stats['raw'] / n, fd.stats['kept'] / n, 'after dedupe', len(c['star']) / n, 'lost to bound', fd.stats['lost'] / fd.stats['want'])
    for t in np.linspace(0, 10 * YR, 40): a = fd.active(st, G.SUN + G.VSUN * t * KMS / KPC_AU, t, c); num.append(len(a['u'])); half.append((a['u'] < 1).sum())
    print('active per million stars: u<4.5', np.mean(num) / n * 1e6, 'u<1', np.mean(half) / n * 1e6)
    s = fd.share(c, G.SUN, 0.); fd._vs = st['v']; print('share<1:', ((s > 0) & (s < 1)).sum() / (s > 0).sum())


def anomalies():
    """How often an event needs more than one point lens, and what the finite-source work is."""
    n = 150000; yr = 30; T = yr * YR; st = F.star_field(1.087, -2.389, .5, n); fd = F.Field(); c = fd.candidates(st, G.SUN + G.VSUN * T / 2 * KMS / KPC_AU, 0., T, G.VSUN); e = fd.events(st, G.SUN, 0., T, c=c); s = np.where(e['kind'] == G.STAR)[0]; dev = []; w = dict(points=0, filled=0, cells=0); comp = 0
    for i in s:
        k = systems.System(e['id'][i], e['m1'][i], e['q'][i], e['re'][i], e['part'][i])
        if k.simple(): dev.append(0.); continue
        t = e['t0'][i] + np.linspace(-1, 1, 1201) * e['te'][i]; p, _ = fd.path(c, st, G.SUN, e['cand'][i], t); z, m = k.at(t); A, C = multi.magnify(p, z, m); dev.append(np.abs(A / single.amp(np.hypot(e['u0'][i], (t - e['t0'][i]) / e['te'][i])) - 1).max()); comp += 1
        rho = RSUN / (e['re'][i] * e['ds'][i] / e['dl'][i]); q = {}; multi.light(p[::10], rho, [.55], z[600:601], m, stats=q); [w.__setitem__(a, w[a] + q[a]) for a in w]
    dev = np.array(dev); print('star events', len(s), 'of', len(e['t0']), 'not simple', comp, 'dev>1%', (dev > .01).mean(), 'dev>5%', (dev > .05).mean(), 'dev>20%', (dev > .2).mean(), 'close pairs', ((e['part'][s] == 0) & (e['q'][s] > 0)).mean(), 'in wide pairs', (e['part'][s] > 0).mean(), w)


def errors():
    """Cheap runtime forms against exact ones."""
    for r in (.01, .1, .5, 2.): u = np.linspace(0, max(4 * r, 1), 200) + 1e-9; x = single.disc_limb(u, r, .55); print('rho', r, 'softened formula: max error', np.abs(single.amp_runtime(u, r, gamma=.55) / x - 1).max())
    z, b0, b1 = single.near_table(64)
    for r in (.01, .05, .1, .2, .5): u = np.linspace(1e-6, 7.9 * r, 300); a = single.amp(u) * (np.interp(u / r, z, b0) - .55 * np.interp(u / r, z, b1)); print('rho', r, '64-entry table: max error', np.abs(a / single.disc_limb(u, r, .55) - 1).max())
    # diffraction: averaged over a 30 per cent band and a source of 0.3
    for w in (.3, 1., 3., 6.7):
        g = np.random.default_rng(1); d = []
        for u in (0., .3, 1., 2.): q = u + .3 * np.sqrt(g.random(60)) * np.exp(2j * np.pi * g.random(60)); ex = np.mean([single.wave_amp(w * k, abs(x)) for x, k in zip(q, g.uniform(.85, 1.15, 60))]); d.append(float(single.amp_runtime(u, .3, w)) - ex)
        print('w', w, 'softened minus exact at u = 0, .3, 1, 2:', np.round(d, 2), 'cap', single.wave_cap(w))
    t = time.time(); multi.magnify(np.linspace(-1, 1, 200000) + .1j, multi.binary(1., .3)[0][None], multi.binary(1., .3)[1]); print('two-lens point solve us', (time.time() - t) / .2)


def kinds():
    for l, b in ((1.087, -2.389), (2.2975, -5.8574)):
        r = G.sightline(l, b, n=3000000); w = r['w'] / r['w'].sum(); print(l, b, {G.KINDS[k]: round(float(w[r['kind'] == k].sum()), 4) for k in range(6)}, 't>120 d: BH', w[(r['te'] > 120) & (r['kind'] == G.BH)].sum() / w[r['te'] > 120].sum(), 'companion', w[r['two']].sum(), 'tE<0.5', w[r['te'] < .5].sum())
        o = G.density(G.SUN + np.linspace(.01, 8, 800)[:, None] * G.direction(l, b)); x = np.linspace(.01, 8, 800); g = x * (1 - x / 8); t = 4 * np.pi * RG * (o * g).sum(1) * .01 / KPC_AU; print('  tau to 8 kpc by thin, thick, bulge, halo (1e-6):', np.round(t[:4] * 1e6, 2))
    for w in ('LMC', 'SMC'):
        l, b, s, x = G.cloud(w); r = G.sightline(l, b, source=s, extra=x, n=2000000); print(w, 'tau', r['tau'] * 1e7, 'G', r['gamma'] * 1e7, 'tE', r['te_mean'])


if __name__ == '__main__': globals()[sys.argv[1]]()
