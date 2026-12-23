"""Picture sheets and animations. python3 pictures.py <name> <out dir>; names are the functions below."""
import sys, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import single, multi, view, maps, galaxy as G, finder as F, systems
from units import *

INK, SOFT, GRID = '#191919', '#666666', '#e4e4e4'; BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlesize': 11, 'axes.titlecolor': INK, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .6, 'axes.axisbelow': True, 'lines.linewidth': 2, 'legend.frameon': False})
GAM = np.array([.45, .55, .72])     # limb darkening red, green, blue, sun-like star (PRIOR)
OUT = 'out'


def save(f, name, dpi=130): os.makedirs(OUT, exist_ok=True); f.savefig(f'{OUT}/{name}.png', dpi=dpi, facecolor=f.get_facecolor()); plt.close(f)


def tone(x, white): x = np.clip(np.nan_to_num(x) / white, 0, None); return np.clip(np.arcsinh(x * 12) / np.arcsinh(12.), 0, 1)


def colour(T):
    """Star colour from a black body at 620, 540, 460 nm, green = 1 at 6000 K balance."""
    l = np.array([620., 540, 460]) * 1e-9; p = lambda t: 1 / l**5 / np.expm1(.014388 / (l * np.asarray(t, float)[..., None])); c = p(T) / p(6000.); return c / c.mean(-1, keepdims=True)


def frame(ax): ax.grid(False); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]


def ring_panel(ax, u, rho, half, zl=np.array([0j]), el=np.array([1.]), n=360, white=None, marks=True, crit=None, col=None):
    im = view.rays(n, half, 3, zl, el, np.array([u]), np.array([rho]), np.array([[1., 1, 1] if col is None else col]), GAM[None]); w = white or 1 / (np.pi * rho**2) * (2 * half / n)**2 * 1.3
    ax.imshow(np.clip(im / w, 0, 1)**(1 / 2.2), extent=[-half, half, -half, half], origin='lower', interpolation='bilinear'); frame(ax)
    if marks:
        t = np.linspace(0, 2 * np.pi, 200)
        if crit is None: ax.plot(np.cos(t), np.sin(t), lw=.7, color='#6f8cb8', ls=(0, (4, 4)))
        else: ax.plot(crit.real, crit.imag, '.', ms=.6, color='#6f8cb8')
        ax.plot(zl.real, zl.imag, '+', ms=6, color='#8aa0c0', mew=1); ax.plot(u.real + rho * np.cos(t), u.imag + rho * np.sin(t), lw=.8, color='#f2a600')
    ax.set_xlim(-half, half); ax.set_ylim(-half, half)


def event():
    """One lens, one star of 0.12 Einstein radii passing at 0.06."""
    rho, u0 = .12, .06; t = np.linspace(-1.6, 1.6, 900); u = np.hypot(t, u0); f = plt.figure(figsize=(12, 7.6)); g = f.add_gridspec(2, 5, height_ratios=[1.35, 1], hspace=.28, wspace=.06, left=.06, right=.945, top=.92, bottom=.05)
    a = f.add_subplot(g[0, :3]); a.plot(t, single.amp(u), color=SOFT, lw=1.2, ls='--'); a.plot(t, single.disc_limb(u, rho, GAM[1]), color=BLUE); a.set_ylim(0, 22); a.set_xlim(-1.6, 1.6)
    a.set_xlabel('time from peak (Einstein times)'); a.set_ylabel('brightness, times normal'); a.set_title('A star passes behind a point mass'); a.text(.13, 16.6, 'dashed: point source, peaks at %.1f' % single.amp(u0), color=SOFT); a.text(.2, 12, 'real star of radius 0.12', color=INK)
    b = f.add_subplot(g[0, 3:]); q = np.linspace(-.3, .3, 400); r = np.hypot(q, u0); L = [single.disc_limb(r, rho, k) for k in GAM]
    for y, c, n in zip((L[0] / L[1], L[2] / L[1]), (ORANGE, BLUE), ('red / green', 'blue / green')): b.plot(q, 100 * (y - 1), color=c, label=n)
    b.legend(loc='lower center'); b.yaxis.tick_right(); b.yaxis.set_label_position('right'); b.set_xlim(-.3, .3); b.set_title('Colour change at the peak (limb darkening)'); b.set_xlabel('time from peak'); b.set_ylabel('per cent', labelpad=2); b.tick_params(axis='y', pad=1)
    for i, s in enumerate((-1.2, -.35, 0, .2, .8)): x = f.add_subplot(g[1, i]); ring_panel(x, s + 1j * u0, rho, 1.75); x.set_title('t = %+.2f, light × %.1f' % (s, single.disc_limb(np.hypot(s, u0), rho, .55)), fontsize=10); a.plot([s], [single.disc_limb(np.hypot(s, u0), rho, .55)], 'o', ms=8, color=BLUE, mec='white', mew=2)
    f.text(.06, .015, 'Lower row: traced pictures. Dashed: Einstein ring. Yellow: where the star would be without the lens.', color=SOFT, fontsize=9); save(f, '01-single-event')


def caustics():
    """Two-lens caustics as maps, with one crossing light curve."""
    f = plt.figure(figsize=(12, 10)); g = f.add_gridspec(3, 4, height_ratios=[1, 1, .95], hspace=.3, wspace=.08, left=.055, right=.985, top=.94, bottom=.06); cases = [(.6, .5), (1., .5), (2.2, .5), (1.15, .03)]
    for i, (s, q) in enumerate(cases):
        z, e = multi.binary(s, q); X, Y = multi.critical(z, e, 1500); h = 1.15 if i < 3 else .8; c0 = 0j if i < 3 else .15 + 0j
        n = 500; H = 2.9 + abs(z).max(); m = 5000; x = np.linspace(-H, H, m, endpoint=False) + H / m; zz = x[None] + 1j * x[:, None]; y = zz - sum(ek / np.conj(zz - zk) for ek, zk in zip(e, z)) - c0
        k = np.histogram2d(y.imag.ravel(), y.real.ravel(), n, [[-h, h]] * 2)[0] * (2 * H / m)**2 / (2 * h / n)**2
        a = f.add_subplot(g[0, i]); a.imshow(np.log10(np.clip(k, 1, 60)), extent=[-h, h] * 2, origin='lower', cmap='magma', vmin=0, vmax=1.7); frame(a); a.set_title('separation %.2f, masses 1 : %g' % (s, q), fontsize=10)
        b = f.add_subplot(g[1, i]); b.plot(X.real, X.imag, '.', ms=.8, color=BLUE); b.plot(Y.real, Y.imag, '.', ms=.8, color=ORANGE); b.plot(z.real, z.imag, '+', color=INK); b.set_aspect('equal'); b.set_xlim(-2.2, 2.2); b.set_ylim(-2.2, 2.2); b.tick_params(labelsize=8, labelleft=i == 0)
        if i == 0: a.text(0, -.09, 'brightening of a source at each place (log, 1 to 50)', transform=a.transAxes, color=SOFT, fontsize=9); b.text(-2.1, 1.85, 'critical curve', color=INK, fontsize=9); b.text(-2.1, 1.55, '(blue) and caustic (orange)', color=INK, fontsize=9)
    z, e = multi.binary(1., .5); t = np.linspace(-1.1, 1.1, 1600); p = multi.track(t, 0, .12, 1, .5); A, C = multi.magnify(p, z[None], e); L = multi.light(p, .012, [.55], z, e)[0]
    a = f.add_subplot(g[2, :3]); a.fill_between(t, 0, 46, where=C == 5, color='#dfeaf9', lw=0); a.plot(t, np.minimum(A, 60), color=SOFT, lw=1, ls='--'); a.plot(t, L, color=BLUE); a.set_ylim(0, 46); a.set_xlim(-1.1, 1.1); a.set_ylabel('brightness, times normal'); a.set_xlabel('time (Einstein times)')
    a.set_title('Crossing the second case: five images in the shaded spans, three elsewhere'); a.text(-1.05, 41, 'dashed: point source. solid: star of radius 0.012', color=SOFT, fontsize=9)
    i = np.where(np.diff(C) == 2)[0][0] + 45; X, Y = multi.critical(z, e, 1500); b = f.add_subplot(g[2, 3]); ring_panel(b, p[i], .05, 1.7, z, e, 420, crit=X); b.set_title('the images just inside', fontsize=10); a.plot(t[i], L[i], 'o', ms=8, color=BLUE, mec='white', mew=2); save(f, '02-caustics')


def planet():
    """OGLE-2005-BLG-390 with published numbers."""
    z, e = multi.binary(1.61, 7.6e-5); z = z - z[0]; rho = .0254; te = 11.03; ph = np.exp(-1j * (np.pi - 2.756)); P = lambda t: (np.asarray(t) / te + .359j) * ph
    t = np.linspace(-25, 25, 1500); a0 = single.disc_uniform(abs(P(t)), rho); d = np.linspace(8.4, 12, 500); L = multi.light(P(d), rho, GAM, z, e); X, Y = multi.critical(z, e, 4000)
    f = plt.figure(figsize=(12, 7.6)); g = f.add_gridspec(2, 4, height_ratios=[1.25, 1], hspace=.34, wspace=.12, left=.06, right=.985, top=.93, bottom=.05)
    a = f.add_subplot(g[0, :2]); a.plot(t, a0, color=BLUE); a.plot(d, L[1], color=BLUE); a.axvspan(8.4, 12, color='#fdeee3', lw=0); a.set_xlabel('days from 31 July 2005'); a.set_ylabel('brightness, times normal'); a.set_title('OGLE-2005-BLG-390: star of 0.22 M☉ with a planet of 5.5 Earth masses')
    b = f.add_subplot(g[0, 2:]); b.plot(d, single.disc_uniform(abs(P(d)), rho), color=SOFT, lw=1.2, ls='--'); b.plot(d, L[1], color=ORANGE); b.set_title('The planet, on 10 August'); b.set_xlabel('days from 31 July'); b.text(8.45, 1.36, 'dashed: the star alone', color=SOFT, fontsize=9)
    i = np.argmax(L[1] - single.disc_uniform(abs(P(d)), rho))
    for j, k in enumerate((60, i - 45, i, i + 60)):
        c = f.add_subplot(g[1, j]); w = z[1]; h = .11; im = view.rays(420, h, 3, z - w, e, np.array([P(d[k]) - w]), np.array([rho]), np.ones((1, 3)), GAM[None]); c.imshow(np.clip(im / (1 / (np.pi * rho**2) * (2 * h / 420)**2 * 1.3), 0, 1)**.45, extent=[-h, h] * 2, origin='lower'); frame(c)
        q = X.ravel() - w; q = q[abs(q) < .15]; c.plot(q.real, q.imag, '.', ms=.7, color='#6f8cb8'); c.plot(0, 0, '+', color='#f2a600'); c.set_xlim(-h, h); c.set_ylim(-h, h); c.set_title('day %.2f' % d[k], fontsize=10); b.plot(d[k], L[1][k], 'o', ms=8, color=ORANGE, mec='white', mew=2)
    f.text(.06, .015, 'Lower row: close-up of the outer image where the planet (+) sits, 0.22 Einstein radii wide. Blue: the planet\'s own critical curve.', color=SOFT, fontsize=9); save(f, '03-planet-event')


def quasar_map(n=1000, half=10., seed=5): return maps.magnification_map(.394, .395, .394, half, n, mass=.3, spread=.6, seed=seed, cell=.04, K=24)


def quasar():
    """Einstein Cross image A: all the matter in stars."""
    m, s, c = quasar_map(); n = m.shape[0]; px = 20 / n; th, rl, rs = maps.scale_quasar(.0394, 1.695); v = 600 * KMS * YR / rl      # lens-plane speed 600 km/s (PRIOR), Einstein radii of 1 Msun a year
    f = plt.figure(figsize=(12, 9.6)); g = f.add_gridspec(2, 2, height_ratios=[1.35, 1], width_ratios=[1, 1], hspace=.24, wspace=.1, left=.06, right=.985, top=.94, bottom=.065)
    a = f.add_subplot(g[0, 0]); a.imshow(-2.5 * np.log10(np.maximum(m, .05) / m.mean()), extent=[0, 20, 0, 20], origin='lower', cmap='magma_r', vmin=-2, vmax=2); frame(a); a.set_title('Brightening behind the stars of the lens galaxy (20 Einstein radii wide)', fontsize=10)
    x = np.linspace(100, 900, 2400); y = 420 + .22 * (x - 100); a.plot(x * px, y * px, color='white', lw=1.6); yr = np.hypot(x - x[0], y - y[0]) * px / v
    b = f.add_subplot(g[0, 1]); r = 60; q = maps.smooth(m, 1.2 / px, 'thin'); b.imshow(-2.5 * np.log10(q / m.mean()), extent=[0, 20, 0, 20], origin='lower', cmap='magma_r', vmin=-2, vmax=2); frame(b); b.set_title('The same for a source of half-light radius 1.2: ripples wash out', fontsize=10); b.plot(x * px, y * px, color='white', lw=1.6)
    d = f.add_subplot(g[1, :])
    for r, col, nm in ((.06, BLUE, '0.06, blue light'), (.25, ORANGE, '0.25, infrared'), (1.2, AQUA, '1.2, cool outer disc')):
        k = maps.along(maps.smooth(m, r / px, 'thin'), x, y); d.plot(yr, -2.5 * np.log10(k / m.mean()), color=col, label='source radius ' + nm)
    d.invert_yaxis(); d.set_xlim(0, yr[-1]); d.legend(ncol=3, loc='upper center', bbox_to_anchor=(.5, 1.02)); d.set_ylim(1.7, -2.2); d.set_ylabel('magnitudes, brighter upwards'); d.set_xlabel('years at 600 km/s across the lens galaxy'); d.axhline(0, color=SOFT, lw=.8)
    d.set_title('Light along the white line', pad=14); save(f, '04-quasar-map'); print('stats', c, 'mean', m.mean(), 'px', px, 'scales', th, rl, rs, 'v', v, [(r, (maps.smooth(m, r / px, 'thin') / m.mean()).std()) for r in (.03, .06, .12, .25, .5, 1.2, 2.5, 5)])


def sky(n=16000, half=.018, seed=11):
    st = F.star_field(1.087, -2.389, half, n, seed); rng = np.random.default_rng(seed + 1); mag = 21 - np.log10(1 / np.maximum(rng.random(n), 1e-5)) / .32
    st['mag'] = mag; st['flux'] = 10**(-.4 * (mag - 18)); st['T'] = np.where(mag < 17, rng.normal(4500, 350, n), rng.normal(5600, 700, n)).clip(3300, 9000); st['rad'] = np.interp(mag, [11, 13, 15.5, 17.5, 19, 21], [90, 35, 11, 3, 1.4, .9]); return st


def draw(st, w, h, cx, cy, asec_px, flux, shift=None, sigma=1.1):
    x = -(st['l'] - cx) * np.cos(np.deg2rad(cy)) * 3600 / asec_px + w / 2; y = -(st['b'] - cy) * 3600 / asec_px + h / 2; p = x + 1j * y
    if shift is not None: p = p + shift
    k = (x > -20) & (x < w + 20) & (y > -20) & (y < h + 20); return view.splat(np.zeros((h, w, 3)), p[k], flux[k], sigma, colour(st['T'][k]))


def pick(st, e, lo=8, hi=40):
    s = (e['te'] > 12) & (e['te'] < 90) & (e['kind'] >= G.STAR) & (st['mag'][e['star']] < 19.6) & (abs(st['l'][e['star']] - 1.087) < .009) & (abs(st['b'][e['star']] + 2.389) < .01); i = np.where(s)[0]; return i[np.argmin(e['u0'][i])]


def field():
    """A bulge star field before and at the peak of an event the finder found."""
    st = sky(); fd = F.Field(); e = fd.events(st, G.SUN, 0, 200 * YR); i = pick(st, e); s = e['star'][i]; A = single.amp(e['u0'][i]); cx, cy = st['l'][s] + .0012, st['b'][s] - .0008; W, H, a = 560, 456, .1
    L1, F0 = [], st['flux']; F1 = F0.copy(); F1[s] *= A; f = plt.figure(figsize=(12.4, 9.7), facecolor='#101114'); g = f.add_gridspec(2, 2, height_ratios=[1.5, 1], hspace=.14, wspace=.03, left=.05, right=.985, top=.95, bottom=.09)
    sx = -(st['l'][s] - cx) * np.cos(np.deg2rad(cy)) * 3600 / a + W / 2; sy = -(st['b'][s] - cy) * 3600 / a + H / 2
    for j, (fl, nm) in enumerate(((F0, 'a year before'), (F1, 'at the peak: one star %.0f times brighter' % A))):
        x = f.add_subplot(g[0, j]); im = draw(st, W, H, cx, cy, a, fl); x.imshow(tone(im, .6)); frame(x); x.set_title(nm, color='#eeeeee'); x.add_patch(plt.Circle((sx, sy), 14, fill=False, ec='#f2a600', lw=1.2)); y0, x0 = int(sy) - 14, int(sx) - 14; z = x.inset_axes([.7, .02, .28, .344]); z.imshow(tone(im[y0:y0 + 29, x0:x0 + 29], .6), interpolation='nearest'); frame(z); [q.set_visible(True) for q in z.spines.values()]; [q.set_color('#f2a600') for q in z.spines.values()]
    d = f.add_subplot(g[1, :], facecolor='#101114'); t = np.linspace(-4, 4, 1200) * e['te'][i]; d.plot(t, single.amp(np.hypot(e['u0'][i], t / e['te'][i])), color='#338ced'); d.set_yscale('log'); d.grid(color='#2b2d33'); d.tick_params(colors='#9c9c9c')
    d.set_xlabel('days from the peak, year %.1f' % (e['t0'][i] / YR), color='#9c9c9c'); d.set_ylabel('brightness, times normal', color='#9c9c9c'); d.set_yticks([1, 2, 5, 10, 20, 50][:4 + (A > 12) + (A > 30)]); d.get_yaxis().set_major_formatter('{x:g}'); d.minorticks_off(); d.set_xlim(t[0], t[-1])
    d.set_title('Found by the event finder: %s of %.2f M☉ at %.1f kpc, star at %.1f kpc, Einstein time %.0f days' % (G.KINDS[e['kind'][i]], e['m'][i], e['dl'][i], e['ds'][i], e['te'][i]), color='#eeeeee')
    f.text(.05, .012, 'Simulated field 56 x 46 arcsec out of 130 x 130, 16,000 stars; %d events with u below 1 in 200 years.' % len(e['t0']), color='#9c9c9c', fontsize=9); save(f, '05-star-field')


def durations():
    """Measured against simulated event durations. Nothing fitted."""
    sys.path.insert(0, 'tests'); from test_surveys import OGLE
    f, a = plt.subplots(1, 3, figsize=(13, 5)); f.subplots_adjust(left=.055, right=.985, wspace=.24, bottom=.19, top=.9); r = G.sightline(1.087, -2.389, n=3000000); st = F.star_field(1.087, -2.389, .5, 200000); e = F.Field().events(st, G.SUN, 0, 40 * YR)
    b = np.logspace(-2, 3.2, 40); h, _ = np.histogram(r['te'], b, weights=r['w']); w = np.log10(b[1] / b[0]); mid = np.sqrt(b[1:] * b[:-1]); x = a[0]; x.plot(mid, h / w * 1e6, color=BLUE); b2 = np.logspace(-2, 3.2, 21); c, _ = np.histogram(e['te'], b2); w2 = np.log10(b2[1] / b2[0]); N = 200000 * 40
    k = c > 0; x.errorbar(np.sqrt(b2[1:] * b2[:-1])[k], c[k] / N / w2 * 1e6, np.sqrt(c[k]) / N / w2 * 1e6, fmt='o', ms=5, color=INK, lw=1); x.set_xscale('log'); x.set_yscale('log'); x.set_ylim(3e-2, 80); x.set_xlabel('Einstein time (days)'); x.set_ylabel('events per million stars per year per decade')
    q = np.array([.7, 3.]); x.plot(q, 2.2 * (q / 2)**3, color=SOFT, lw=1.2, ls='--'); q = np.array([150., 700]); x.plot(q, 8 * (q / 170)**-3, color=SOFT, lw=1.2, ls='--'); x.text(300, 3., 'slope −3', color=SOFT, fontsize=9); x.text(.25, 14, 'slope +3', color=SOFT, fontsize=9); x.text(.012, 5.5, 'free planets', color=SOFT, fontsize=9); x.set_title('Simulated toward l = 1.1°, b = −2.4°'); x.text(.03, .94, 'line: integral. dots: finder, %d events' % len(e['t0']), transform=x.transAxes, color=SOFT, fontsize=9)
    n = list(OGLE); R = [G.sightline(v[0], v[1], tmax=300) for v in OGLE.values()]; y = np.arange(4); er = [1.1, 1.2, 1.5, 3.4]
    x = a[1]; x.errorbar([OGLE[i][4] for i in n], y + .1, xerr=er, fmt='o', ms=8, color=INK, label='OGLE-IV, measured'); x.plot([q['te_mean'] for q in R], y - .1, 'D', ms=8, color=BLUE, label='this model'); x.set_yticks(y, ['%s\nb = %.1f°' % (i, OGLE[i][1]) for i in n]); x.set_xlim(0, 40); x.set_ylim(3.6, -.6); x.set_xlabel('mean Einstein time (days)'); x.set_title('Duration'); x.legend(loc='upper left', bbox_to_anchor=(-.02, .8), fontsize=9)
    x = a[2]; x.errorbar([OGLE[i][3] for i in n], y + .1, xerr=[1.4, 1.2, 1.1, .5], fmt='o', ms=8, color=INK); x.plot([q['gamma'] * 1e6 for q in R], y - .1, 'D', ms=8, color=BLUE); x.set_yticks(y, ['b = %.1f°' % OGLE[i][1] for i in n]); x.set_xlim(0, 45); x.set_ylim(3.6, -.6); x.set_xlabel('events per million stars per year'); x.set_title('Rate: too high close to the plane')
    f.text(.055, .025, 'Measured values: OGLE-IV, Mróz et al. 2019, table 7 (read through a search extract). Model masses and shapes are those already in milky-way.ts; no rate was adjusted.', color=SOFT, fontsize=9); save(f, '06-durations')
    for i, q in zip(n, R): print(i, 'tau %.2f G %.1f tE %.1f' % (q['tau'] * 1e6, q['gamma'] * 1e6, q['te_mean']), OGLE[i][2:])


def approach():
    """One event at five zooms: point, moved point, two images, arcs, traced picture. Same light in all."""
    rho = .09; u = .22 + .1j; f, a = plt.subplots(1, 5, figsize=(15, 4.1), facecolor='#101114'); f.subplots_adjust(left=.01, right=.99, wspace=.04, top=.84, bottom=.1); A = single.disc_limb(abs(u), rho, .55)
    for x, (th, nm) in zip(a, ((.03, 'far: a single star'), (.4, 'ring 0.4 px: light centre moves'), (2.5, 'ring 2.5 px: two stars'), (14, 'ring 14 px: arcs begin'), (55, 'ring 55 px: traced picture'))):
        n = 161; img = np.zeros((n, n, 3)); c = 80 + 80j; w = view.share_images(th * np.sqrt(abs(u)**2 + 4)); res = rho * th > .25
        if res:
            t = view.rays(n, (n / 2) / th, 12, np.array([0j]), np.array([1.]), np.array([u]), np.array([rho]), np.ones((1, 3)), GAM[None])
            from scipy.ndimage import gaussian_filter
            img = gaussian_filter(t, (.9, .9, 0))
        else:
            for k, s in (('point', 1 - w), ('images', w)): p, q = view.spots(u, th, k, A); view.splat(img, p + c, q * s, .9)
        tot = img.sum() / 3; x.imshow(np.clip(img / img.max() * 1.05, 0, 1)**.5, origin='lower', interpolation='nearest'); frame(x); x.set_title(nm, color='#eeeeee', fontsize=11); x.text(80, -11, 'total light %.3f' % tot, color='#9c9c9c', ha='center')
        if th > 1: q = np.linspace(0, 2 * np.pi, 200); x.plot(80 + th * np.cos(q), 80 + th * np.sin(q), lw=.6, color='#6f8cb8', ls=(0, (5, 5)))
    save(f, '07-zoom', 140); print('A', A, single.amp(abs(u)))


def band(p):
    """Smooth Milky Way glow behind the stars, as brightness per square pixel at source position p."""
    q = p * np.exp(-.5j); y = q.imag - .15 * np.sin(q.real * .9); d = sum(np.sin((k * q.real + .7 * k * y) * 1.3 + k * k) * np.cos(k * y * 1.7 + 2 * k) / k for k in range(1, 9)); g = np.exp(-(y / .75)**2) * (1.1 - .75 / (1 + np.exp(-(d - .15) * 5)) * np.exp(-(y / .4)**2))
    return g[..., None] * np.array([1.08, 1., .86]) * .009 + .0022 * np.array([.8, .9, 1.1])


def hole_sky(n=26000, seed=3, half=4.2):
    rng = np.random.default_rng(seed); p = (rng.uniform(-1, 1, n) + 1j * rng.uniform(-.75, .75, n)) * half; p = p[rng.random(n) < .25 + .75 * np.exp(-((p * np.exp(-.5j)).imag / .8)**2)]; n = len(p)
    fl = np.minimum(.006 * rng.random(n)**(-1 / 1.05), 4.); T = rng.choice([3600, 4500, 5800, 8000, 15000], n, p=[.25, .3, .25, .13, .07]).astype(float); return p, fl, T


def hole_frame(c, sky_, w=1200, h=760, scale=150., lens=True):
    """Exact images of point stars round a bare hole at c, and the glow looked up along the bent rays. Ring: `scale` pixels."""
    p, fl, T = sky_; o = w / 2 + 1j * h / 2; col = colour(T); X, Y = np.meshgrid(np.arange(w), np.arange(h)); th = (X + 1j * Y - o) / scale; d = th - c; b = th - (1 / np.conj(np.where(d == 0, 1e-9, d)) if lens else 0); img = band(b)
    if not lens: return view.splat(img, p * scale + o, fl, 1.1, col)
    u = p - c; r = np.maximum(np.abs(u), 1e-5); x, y, m, k = single.images(r); e = u / r
    for z, q in ((x, m), (y, k)): q = np.minimum(q, 300); s = q * fl > 1e-3; view.splat(img, ((z * e + c) * scale + o)[s], (q * fl)[s], 1.1, col[s])
    return img


def hole():
    """Near view: a bare 10 Msun hole 100,000 km away in front of the Milky Way; ring 1.4 degrees."""
    s = hole_sky(); f, a = plt.subplots(1, 2, figsize=(16, 5.6), facecolor='#101114'); f.subplots_adjust(left=.005, right=.995, wspace=.015, top=.92, bottom=.02)
    for x, l, t in zip(a, (False, True), ('without the hole', 'a bare 10 M☉ hole at 100,000 km: no disc and no glow of its own; ring radius 1.4°')): x.imshow(tone(hole_frame(0j, s, lens=l), .22)); frame(x); x.set_title(t, color='#eeeeee')
    save(f, '08-bare-hole', 140)


def cluster_star():
    """A star near a cluster's critical curve, with the cluster's loose stars."""
    th = .3; mu = 155 / th; kr = .75; g = 1 / (mu * kr); kappa = 1 - (kr + g) / 2; gamma = (kr - g) / 2; ks = .008; ob = []
    m, s, c = maps.magnification_map(kappa, gamma, ks, 1.6, 1600, mass=.3, seed=2, cell=.03, K=8, margin=2.5, aspect=1.); px = 3.2 / 1600; the, rl, rs = maps.scale_quasar(.544, 1.49); star = 180 * RSUN / rs; v = 1000 * KMS * YR / rs
    f = plt.figure(figsize=(12, 8.6)); G_ = f.add_gridspec(2, 1, height_ratios=[1, 1.15], hspace=.25, left=.07, right=.985, top=.95, bottom=.07); a = f.add_subplot(G_[0]); a.imshow(np.log10(np.maximum(m[500:1100], 1)), extent=[0, 3.2, 0, 1.2], origin='lower', cmap='magma', vmin=1.5, vmax=4, aspect='auto'); a.grid(False); a.set_title('Brightening behind a cluster, 0.3″ from its critical curve, broken up by loose stars (log, 30 to 10,000)'); a.set_xlabel('Einstein radii of one solar mass'); a.set_yticks([])
    x = np.arange(1600); j = 800; a.axhline((j - 500) * px, color='white', lw=1); L = m[j - 1:j + 2].mean(0); b = f.add_subplot(G_[1]); b.plot(x * px / v, L, color=BLUE, lw=1.3); b.set_yscale('log'); b.axhline(mu, color=SOFT, lw=1, ls='--'); b.text(.99, .95, 'dashed: smooth cluster, %d. Averaged over 0.002 Einstein radii, 8 times the star radius' % mu, transform=b.transAxes, ha='right', color=SOFT, fontsize=9); b.set_ylim(100, 5000); b.set_xlim(0, 3.2 / v); b.set_xlabel('years at 1000 km/s'); b.set_ylabel('brightness, times normal'); b.set_title('Light of one blue supergiant'); save(f, '09-cluster-star')
    print('mean', m.mean(), 'want', mu, 'peak', L.max(), 'star radius', star, 'px', px, 'theta_E uas', the, 'v', v, c)


def supernova():
    """Supernovae behind the same stars: the fireball grows at 10,000 km/s, so sharp caustics act early and blur later."""
    m, *_ = maps.magnification_map(.394, .395, .394, 1.2, 1200, mass=.3, spread=.6, seed=9, cell=.012, K=12, margin=5.); px = 2.4 / 1200; rs = maps.scale_quasar(.0394, 1.695)[2]; day = np.linspace(12, 150, 70); r = 1e4 * KMS * day / rs
    f, a = plt.subplots(1, 2, figsize=(12.5, 5.6), width_ratios=[1, 1.25]); f.subplots_adjust(left=.02, right=.985, top=.9, bottom=.11, wspace=.16); a[0].imshow(-2.5 * np.log10(np.maximum(m, .05) / 4.735), origin='lower', cmap='magma_r', vmin=-2, vmax=2); frame(a[0]); a[0].set_title('Stars of the lens galaxy, 2.4 Einstein radii wide')
    S = [maps.smooth(m, q / px / 2**.5, 'disc') for q in r]; g = np.hypot(*np.gradient(np.log(maps.smooth(m, 4)))); pts = []; q = g.copy(); q[:150] = q[-150:] = 0; q[:, :150] = q[:, -150:] = 0
    for k in range(2): j = np.unravel_index(q.argmax(), q.shape); pts.append((j[0], j[1] - 6 + 14 * k)); q[max(j[0] - 200, 0):j[0] + 200, max(j[1] - 200, 0):j[1] + 200] = 0
    q = g + 9 * (np.minimum.outer(np.arange(1200), np.arange(1199, -1, -1)) * 0); q[:200] = q[-200:] = 9; q[:, :200] = q[:, -200:] = 9; pts.append(np.unravel_index(maps.smooth(q, 30).argmin(), q.shape))
    for (y, x), c, n in zip(pts, (BLUE, ORANGE, AQUA), ('A, on a caustic', 'B, on a caustic', 'C, in open ground')):
        L = np.array([s[y, x] for s in S]); a[1].plot(day, L / 4.735, color=c, label=n); a[0].plot(x, y, 'o', ms=9, mfc='none', mec='white', mew=1.8); a[0].text(x + 25, y + 15, n[0], color='white', fontsize=13); a[0].add_patch(plt.Circle((x, y), r[-1] / px, fill=False, ec='white', lw=.8))
    a[1].legend(); a[1].set_xlabel('days since explosion'); a[1].set_ylabel('brightening relative to the smooth lens'); a[1].set_title('Extra factor on three supernovae (thin circles: size at day 150)'); a[1].set_ylim(0, None); save(f, '12-supernova')


def finder_sheet():
    """The next events in a field of 300,000 stars, as the event finder lists them, with companions and planets."""
    st = F.star_field(1.087, -2.389, .5, 300000); fd = F.Field(); T = 3 * YR; c = fd.candidates(st, G.SUN + G.VSUN * T / 2 * KMS / KPC_AU, 0., T, G.VSUN); e = fd.events(st, G.SUN, 0., T, c=c); f, a = plt.subplots(4, 4, figsize=(13, 10)); f.subplots_adjust(left=.05, right=.985, top=.91, bottom=.05, hspace=.6, wspace=.22); n = 0
    for i in range(len(e['t0'])):
        if n == 16: break
        k = systems.System(e['id'][i], e['m1'][i], e['q'][i], e['re'][i], e['part'][i], e['kind'][i] == G.STAR); te = e['te'][i]; t = np.linspace(-2, 2, 1601) * te; x = a.flat[n]; n += 1; p, _ = fd.path(c, st, G.SUN, e['cand'][i], e['t0'][i] + t); L = A = single.amp(np.hypot(e['u0'][i], t / te))
        if not k.simple(): L = np.minimum(multi.magnify(p, *k.at(e['t0'][i] + t))[0], 60)
        x.plot(t, L, color=BLUE, lw=1.8); x.plot(t, A, color=SOFT, lw=1.2, ls='--'); x.set_ylim(.9, max(min(np.nanmax(L) * 1.08, 25), 1.6)); x.set_xlim(t[0], t[-1]); pl = len(k.planets)
        x.set_title('day %d: %s %.2g M☉\n%.1f kpc, %.3g d%s' % (e['t0'][i], G.KINDS[e['kind'][i]], e['m'][i], e['dl'][i], te, [', close pair', ', in a wide pair', ', in a wide pair'][e['part'][i]] if e['q'][i] > 0 else ', %d planet%s' % (pl, 's' * (pl > 1)) if pl else ''), fontsize=9.5)
    f.suptitle('Event finder: the next sixteen events toward l = 1.1°, b = −2.4° (300,000 stars). Days from each peak; brightness, times normal. Dashed: one point lens.', x=.05, ha='left', fontsize=11, color=INK); save(f, '13-event-finder')


def camera():
    """The same event from Earth, from a still point by the Sun, and from 3 AU away; and the light centre's path."""
    M, dl, ds = 2.0, 1.6, 8.; the, re = einstein(M, dl, ds); vr = 45.; te = re / (vr * KMS); re_o = re * ds / (ds - dl); t = np.linspace(-3 * te, 3 * te, 2000); u = (t / te) + .35j; w = 2 * np.pi * t / YR; earth = (np.cos(w + .6) + .45j * np.sin(w + .6)) / re_o
    f, a = plt.subplots(1, 2, figsize=(12.5, 5.2), width_ratios=[1.5, 1]); f.subplots_adjust(left=.06, right=.985, bottom=.12, top=.9, wspace=.16)
    for q, c, n, ls in ((u, INK, 'camera at rest by the Sun', '--'), (u - earth, BLUE, 'camera on Earth', '-'), (u - (2.1 - 2.1j) / re_o, ORANGE, 'camera 3 AU away', '-')): a[0].plot(t, single.amp(abs(q)), color=c, label=n, ls=ls, lw=2 if ls == '-' else 1.3)
    a[0].legend(); a[0].set_xlabel('days'); a[0].set_ylabel('brightness, times normal'); a[0].set_title('Parallax: a lens of 2 M☉ at 1.6 kpc, Einstein time %.0f days' % te); a[0].set_xlim(t[0], t[-1])
    s = the * u / (abs(u)**2 + 2); a[1].plot(s.real, s.imag, color=BLUE); s = the * (u - earth) / (abs(u - earth)**2 + 2); a[1].plot(s.real, s.imag, color=ORANGE, lw=1.3); a[1].set_aspect('equal'); a[1].set_xlabel('milli-arcseconds'); a[1].set_title('Path of the light centre (largest %.1f mas)' % (the * 2**.5 / 4)); a[1].text(.02, 1.06, 'blue: camera at rest. orange: on Earth', transform=a[1].transAxes, color=SOFT, fontsize=9); a[1].set_title('Path of the light centre (largest shift %.1f mas)' % (the * 2**.5 / 4), pad=22); save(f, '10-camera-parallax')


def small():
    """Where tiny lenses stop working: wave limit and source size, toward M31 and toward the bulge."""
    m = np.logspace(-13, -5, 200); f, a = plt.subplots(1, 2, figsize=(12.5, 5)); f.subplots_adjust(left=.06, right=.985, bottom=.13, top=.9, wspace=.18); a[0].plot(m, single.wave_cap(single.wave_w(m, 550)), color=BLUE); a[0].set_ylim(.8, 200)
    for R, c, n in ((1., ORANGE, 'Sun-size star'), (10., AQUA, 'giant, 10 R☉')):
        re = einstein(m, 4., 8.)[1]; a[0].plot(m, np.sqrt(1 + 4 * (re * 2 / (R * RSUN))**2), color=c, label=n + ' in the bulge')
    a[0].plot([], [], color=BLUE, label='diffraction at 550 nm'); a[0].set_xscale('log'); a[0].set_yscale('log'); a[0].legend(); a[0].set_xlabel('lens mass (M☉)'); a[0].set_ylabel('greatest possible brightening'); a[0].set_title('Each effect sets a ceiling; the lowest wins')
    u = np.linspace(0, 3, 300); 
    for w, c in ((1., BLUE), (6.7, ORANGE)): a[1].plot(u, [single.wave_amp(w, x) for x in u], color=c, label='w = %g (%.1g M☉ in green light)' % (w, 1e-10 * w / 6.75))
    a[1].plot(u[12:], single.amp(u[12:]), color=SOFT, ls='--', lw=1.2, label='rays only'); a[1].set_ylim(0, 22); a[1].legend(); a[1].set_xlabel('distance from the line (Einstein radii)'); a[1].set_title('Wave fringes of a point star'); save(f, '11-small-lenses')


# --- animations ------------------------------------------------------------------------------------
def gif(frames, name, ms=60):
    from PIL import Image
    os.makedirs(OUT, exist_ok=True); im = [Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)) for x in frames]; p = im[len(im) // 2].quantize(200); im = [i.quantize(palette=p, dither=0) for i in im]; im[0].save(f'{OUT}/{name}.gif', save_all=True, append_images=im[1:], duration=ms, loop=0, optimize=True)


def _canvas(f): f.canvas.draw(); x = np.asarray(f.canvas.buffer_rgba())[..., :3] / 255.; plt.close(f); return x


def _anim(z, e, path, t, rho, half, name, title, step, h=1.):
    L = multi.light(path, rho, [.55], z, e)[0] if len(z) > 1 else single.disc_limb(np.abs(path), rho, .55); X = multi.critical(z, e, 900)[0] if len(z) > 1 else None; Y = multi.critical(z, e, 900)[1] if len(z) > 1 else None; out = []
    for i in range(0, len(t), step):
        f = plt.figure(figsize=(10, 4.4), dpi=100, facecolor='white'); a = f.add_axes([.005, .02, .43, .9]); ring_panel(a, path[i], rho, half, z, e, 330, crit=X)
        if Y is not None: a.plot(Y.real, Y.imag, '.', ms=.8, color=ORANGE)
        a.set_title(title, fontsize=10); b = f.add_axes([.52, .14, .46, .76]); b.plot(t, L, color='#c9d9ee', lw=1.5); b.plot(t[:i + 1], L[:i + 1], color=BLUE); b.plot(t[i], L[i], 'o', ms=8, color=BLUE, mec='white', mew=2); b.set_ylim(0, L.max() * 1.08); b.set_xlim(t[0], t[-1]); b.set_xlabel('time (Einstein times)'); b.set_ylabel('brightness, times normal'); out.append(_canvas(f))
    gif(out, name)


def anim_single(): t = np.linspace(-1.5, 1.5, 300); _anim(np.array([0j]), np.array([1.]), t + .06j, t, .1, 1.8, 'a1-single-event', 'traced view', 5)
def anim_binary(): z, e = multi.binary(1., .5); t = np.linspace(-1., 1., 600); _anim(z, e, multi.track(t, 0, .12, 1, .5), t, .03, 1.8, 'a2-caustic-crossing', 'two lenses; orange: caustic', 8)


def anim_hole():
    s = hole_sky(); gif([tone(hole_frame(complex(x, .12), s, 900, 520, 110.), .22) for x in np.linspace(-4.6, 4.6, 56)], 'a3-hole-drifts-by', 70)


def anim_quasar():
    m, *_ = quasar_map(700); px = 20 / 700; q = maps.smooth(m, .1 / px, 'thin'); B = -2.5 * np.log10(q / m.mean()); x = np.linspace(80, 620, 500); y = 300 + .2 * (x - 80); L = maps.along(B, x, y); yr = np.hypot(x - 80, y - 300) * px / (600 * KMS * YR / maps.scale_quasar(.0394, 1.695)[1]); out = []
    for i in range(0, 500, 9):
        f = plt.figure(figsize=(10, 4.6), dpi=100, facecolor='white'); a = f.add_axes([.005, .02, .43, .9]); a.imshow(B, origin='lower', cmap='magma_r', vmin=-2, vmax=2); frame(a); a.plot(x[:i + 1], y[:i + 1], color='white', lw=1); a.plot(x[i], y[i], 'o', ms=7, mfc='none', mec='white', mew=1.6); a.set_title('quasar crossing the star pattern', fontsize=10)
        b = f.add_axes([.52, .14, .46, .76]); b.plot(yr, L, color='#c9d9ee', lw=1.5); b.plot(yr[:i + 1], L[:i + 1], color=BLUE); b.invert_yaxis(); b.set_xlabel('years'); b.set_ylabel('magnitudes, brighter upwards'); b.set_xlim(0, yr[-1]); out.append(_canvas(f))
    gif(out, 'a4-quasar')


def anim_field():
    """Thirty years of one field at 110 days a frame (about four years a second). Each frame shows the light averaged over its 110 days."""
    n = 24000; st = sky(n, .02, 21); fd = F.Field(); T = 30 * YR; m = 100; c = fd.candidates(st, G.SUN + G.VSUN * T / 2 * KMS / KPC_AU, 0., T, G.VSUN); e = fd.events(st, G.SUN, 0., T, umax=3., c=c); W, H, a = 900, 560, .15; cx, cy = 1.087, -2.389
    base = draw(st, W, H, cx, cy, a, st['flux'], sigma=.9); X = -(st['l'] - cx) * np.cos(np.deg2rad(cy)) * 3600 / a + W / 2 + 1j * (-(st['b'] - cy) * 3600 / a + H / 2); col = colour(st['T']); out = []; dt = T / m
    for t in np.arange(m) * dt:
        g = single.amp_mean(e['u0'], (t - e['t0']) / e['te'], (t + dt - e['t0']) / e['te']) - 1; s = g > 1e-3; im = base.copy(); view.splat(im, X[e['star'][s]], st['flux'][e['star'][s]] * g[s], .9, col[e['star'][s]])
        f = plt.figure(figsize=(9, 5.6), dpi=100); b = f.add_axes([0, 0, 1, 1]); b.imshow(tone(im, 1.)); frame(b); p = X[e['star'][g > .3]]; b.plot(p.real, p.imag, 'o', ms=14, mfc='none', mec='#f2a600', mew=1.3); b.text(12, 28, 'year %04.1f' % (t / YR), color='white', fontsize=13, bbox=dict(fc='black', ec='none', pad=3)); b.set_xlim(0, W); b.set_ylim(H, 0); out.append(_canvas(f))
    gif(out, 'a5-thirty-years', 90); print('events u<1', (e['u0'] < 1).sum())


if __name__ == '__main__':
    OUT = sys.argv[2] if len(sys.argv) > 2 else 'out'
    for n in sys.argv[1].split(','): globals()[n]()
