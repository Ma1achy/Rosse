"""Two diagrams from the program's own numbers. python3 charts.py CLIMATE.txt PAIR.txt OUTDIR
CLIMATE.txt: `many-suns climate`; PAIR.txt: lines of `many-suns pair AIR - - when=x`."""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as P
from matplotlib.colors import LinearSegmentedColormap as M
INK, SOFT, GRID, BASE = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
P.rcParams.update({'font.family': 'sans-serif', 'font.size': 11, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': BASE, 'axes.spines.top': False, 'axes.spines.right': False})
def climate(p, out):
    d = {}
    for l in open(p): n, y, q, t = l.split(); d.setdefault(n, []).append((float(y), *[np.array(list(map(float, v.split(',')))) for v in (q, t)]))
    names = [('one', 'One star'), ('pair', 'Round a close pair'), ('triple', 'Pair and a far third star'), ('six', 'Six stars')]; lat = np.degrees(np.arcsin((np.arange(24) + .5) / 12 - 1)); cm = M.from_list('b', ['#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e']); top = max(r[1].max() for n, _ in names for r in d[n])
    f, ax = P.subplots(2, 2, figsize=(11, 7.2), sharex=True, sharey=True); edge = np.degrees(np.arcsin(np.linspace(-1, 1, 25)))
    for a, (n, title) in zip(ax.flat, names):
        r = d[n]; y = (np.array([x[0] for x in r]) - 28) * 365.25; q = np.stack([x[1] for x in r], 1); im = a.pcolormesh(np.append(y, 2 * y[-1] - y[-2]), edge, q, cmap=cm, vmin=0, vmax=top); T = np.stack([x[2] for x in r], 1); c = a.contour(y, lat, T, [-10], colors='white', linewidths=2) if T.min() < -10 < T.max() else None
        a.set_title(f'{title}: {q.mean():.0f} W/m², {T.mean():.0f} °C', loc='left', fontsize=11.5, color=INK); a.set_yticks([-60, -30, 0, 30, 60]); a.tick_params(length=0)
    for a in ax[1]: a.set_xlabel('days')
    for a in ax[:, 0]: a.set_ylabel('latitude')
    b = f.colorbar(im, ax=ax, shrink=.75, pad=.02); b.set_label('light on level ground above the air, daily mean, W/m²'); b.outline.set_visible(False); f.suptitle('Heat by latitude over two years, all stars added. White line: edge of lasting ice (-10 °C)', x=.06, ha='left', fontsize=13, color=INK); f.savefig(f'{out}/chart-heat.png', dpi=150); P.close(f)
def pair(p, out):
    v = np.array([list(map(float, l.split())) for l in open(p)]); v = np.concatenate([v[len(v) * 3 // 4:] - [1, 0, 0, 0, 0, 0, 0], v]); x = v[:, 0]; f, a = P.subplots(figsize=(11, 5.2)); full = lambda c: (v[:, c] + v[:, c + 3]) / np.max(v[:, c] + v[:, c + 3])
    for c, h, n in ((2, '#257de0', 'blue light, 0.43 µm'), (3, '#f47230', 'red light, 0.67 µm')): a.plot(x, full(c), color=h, lw=2, label=n)
    a.set_xlim(-.25, .996); a.set_ylim(.25, 1.03); a.grid(axis='y', color=GRID, lw=.8); a.set_axisbelow(True); a.tick_params(length=0); a.set_xlabel('share of one turn of the pair'); a.set_ylabel('light at the planet, share of both stars'); a.legend(frameon=False, loc='lower left', labelcolor=INK); a.set_title('A close pair hides itself twice a turn; the deep dip is redder', loc='left', fontsize=13, color=INK)
    lo = [full(2)[abs(x) < .1].min(), full(2)[abs(x - .5) < .1].min()]; a.annotate('cool star behind', (0, lo[0]), xytext=(0, .79), ha='center', color=SOFT); a.annotate('hot star part hidden', (.5, lo[1]), xytext=(.5, lo[1] - .045), ha='center', color=SOFT); f.tight_layout(); f.savefig(f'{out}/chart-pair.png', dpi=150); print('dips blue', lo, 'red', full(3)[abs(x) < .1].min(), full(3)[abs(x - .5) < .1].min())
climate(sys.argv[1], sys.argv[3]); pair(sys.argv[2], sys.argv[3])
