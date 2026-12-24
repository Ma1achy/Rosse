"""Sheets of the valley: its conditions and its plants as small maps on the same shaded ground.   python3 maps.py IN OUT_PREFIX [x,y,name;...]"""
import sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap as L
src, out = sys.argv[1:3]; a = np.fromfile(src + '.f32', '<f4'); n, dx = int(a[0]), a[1]; m = a[2:].reshape(-1, n, n); names = open(src + '.txt').read().split('\n')
K = 'h t f r n beam cold snow soil wind hum pond tree shrub herb moss bare kt ks kh gx gy cr cg cb'.split(); M = dict(zip(K, m)); kinds = m[len(K):]
spots = [s.split(',') for s in sys.argv[3].split(';')] if len(sys.argv) > 3 else []
ink, soft, face = '#0b0b0b', '#52514e', '#fcfcfb'; plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': ink, 'axes.labelcolor': soft, 'xtick.color': soft, 'ytick.color': soft, 'figure.facecolor': face})
one = lambda c: L.from_list(c, [face, c, '#0d2c4d' if c == '#2a78d6' else '#12310f']); blue, green = one('#2a78d6'), one('#3f8f3a')
shade = np.clip(.82 + .5 * (M['gx'] - M['gy']) / np.sqrt(1 + M['gx'] ** 2 + M['gy'] ** 2), .35, 1.25); half = n * dx / 2000; ext = (-half, half, -half, half)
def panel(ax, v, title, unit, cm, lo=None, hi=None):
    lo = np.percentile(v, 1) if lo is None else lo; hi = np.percentile(v, 99) if hi is None else hi; c = cm(np.clip((v - lo) / max(hi - lo, 1e-6), 0, 1))[..., :3] * np.clip(shade, .55, 1)[..., None]; ax.imshow(c, origin='lower', extent=ext); ax.set_title(title, loc='left', fontsize=12.5, color=ink); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    b = ax.inset_axes([0, -.055, .5, .025]); b.imshow(np.linspace(0, 1, 128)[None], cmap=cm, aspect='auto'); b.set_yticks([]); b.set_xticks([0, 127], [f'{lo:.3g}', f'{hi:.3g} {unit}']); b.tick_params(length=0, labelsize=9.5); [s.set_visible(False) for s in b.spines.values()]
    for i, s in enumerate(spots): ax.plot(float(s[0]) / 1000, float(s[1]) / 1000, 'o', ms=7, mfc=face, mec=ink, mew=1.4); ax.annotate(str(i + 1), (float(s[0]) / 1000, float(s[1]) / 1000), xytext=(6, 5), textcoords='offset points', fontsize=10, color=ink, fontweight='bold')
rows = [('h', 'Height', 'm', 0), ('t', 'Year\'s mean warmth', 'C', 0), ('beam', 'Sun on the ground, share of level', '', 0), ('cold', 'Cold air on clear nights', 'K', 0), ('f', 'Water (1 parched .. 12 under water)', '', 0), ('soil', 'Soil depth', 'm', 0), ('r', 'Reaction (1 sour .. 9 lime)', '', 0), ('n', 'Food (1 poor .. 9 rich)', '', 0), ('snow', 'Months under snow', '', 0), ('wind', 'Gusts that reach the ground', '', 0), ('hum', 'Air humidity', '', 0), ('bare', 'Bare rock and soil', '', 0)]
f, ax = plt.subplots(3, 4, figsize=(20, 16.2), dpi=100); f.subplots_adjust(.02, .04, .98, .93, .05, .17)
for q, (k, t, u, _) in zip(ax.flat, rows): panel(q, M[k], t, u, blue)
f.suptitle(f'The valley: what each place is like ({2 * half:.0f} km across, north up)', x=.02, ha='left', fontsize=17); f.savefig(out + '-conditions.png'); plt.close(f)
f, ax = plt.subplots(3, 5, figsize=(20, 13.2), dpi=100); f.subplots_adjust(.02, .04, .98, .92, .05, .19)
for q, v, k in zip(ax.flat, kinds, names): panel(q, v, k, 'of the ground', green, 0, max(.02, np.percentile(v, 99.5)))
f.suptitle('The valley: where the leading kinds stand (trees, then shrubs, then herbs)', x=.02, ha='left', fontsize=17); f.savefig(out + '-plants.png'); plt.close(f)
c = np.stack([M['cr'], M['cg'], M['cb']], -1) * (shade[..., None] * 2.3); c = np.where(M['pond'][..., None] > .05, [.03, .06, .08], c); c = (1 - np.exp(-c * 1.35)) / (1 - np.exp(-1.35 * 1.6)); c = np.clip(c, 0, 1) ** (1 / 2.2); f = plt.figure(figsize=(16, 16), dpi=100); x = f.add_axes([0, 0, 1, 1]); x.imshow(c, origin='lower', extent=ext); x.axis('off')
for i, s in enumerate(spots): x.plot(float(s[0]) / 1000, float(s[1]) / 1000, 'o', ms=9, mfc='w', mec='k'); x.annotate(f'{i + 1} {s[2]}', (float(s[0]) / 1000, float(s[1]) / 1000), xytext=(9, 7), textcoords='offset points', fontsize=14, color='w', fontweight='bold')
f.savefig(out + '-above.png'); plt.close(f)
