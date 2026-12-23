"""Where regions are and how they gather: python place.py DIR OUT.png    (DIR as for compare.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from charts import INK, SOFT, NAMES, style
from clustering import REGIONS, STARS, ages, dim, excess, xy
from compare import load
COL = dict(smc='#8a5cd6', lmc='#f47230', m33='#00a37f', m31='#257de0', grand_spiral='#d1477a')
def band(ax, x, ys, col, lab, **k):
    y = np.array(ys, float)
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); ax.fill_between(x, np.nanmin(y, 0), np.nanmax(y, 0), color=col, alpha=.14, lw=0); ax.plot(x, np.nanmedian(y, 0), color=col, lw=2.2, label=lab, **k)
d, out = sys.argv[1:3]; old, new = load(d, 'before-first'), load(d, 'after'); f, A = plt.subplots(2, 3, figsize=(20, 12)); A = A.ravel()
s = np.geomspace(20, 3000, 13); mid = np.sqrt(s[1:] * s[:-1])
style(A[0], 'Pairs of regions over chance', 'separation (pc)', 'pairs / pairs of a random disc')
for g in ('lmc', 'm33', 'm31'):
    band(A[0], mid, [excess(xy(q, 1500, g)[0], s, 4) for q in new[g]], COL[g], NAMES[g] + ', now'); A[0].plot(mid, np.nanmedian([excess(xy(q, 1500, g)[0], s, 4) for q in old[g]], 0), color=COL[g], lw=1.3, ls=(0, (2, 2)), label='first pass' if g == 'lmc' else None)
A[0].axhline(1, color=SOFT, lw=1); r = np.array([40, 500.])
for g, a in (('lmc', -.4), ('m33', -.6), ('m31', -1.)): k = {'lmc': 1.5, 'm33': 2., 'm31': 5.}[g]; A[0].plot(r, k * (r / 200) ** a, color=INK, lw=1.2, ls=(0, (6, 3))); A[0].text(r[0] * .95, k * (40 / 200) ** a, f'{NAMES[g]} {a}', ha='right', va='center', fontsize=9)
A[0].text(.33, .93, 'dashed black: measured slopes of young stars\n(Odekon 2008), height free', transform=A[0].transAxes, fontsize=9.5, va='top'); A[0].legend(frameon=False, loc='lower left', fontsize=9.5)
style(A[1], 'Correlation dimension below 500 pc (2: even)', '', 'D, 60-500 pc', False, False); G = ('smc', 'lmc', 'm33', 'm31')
for i, g in enumerate(G):
    n = 200 if g == 'smc' else 617
    for D, dx, c, l in ((old, -.12, '#9a9a9a', 'first pass'), (new, .06, COL[g], 'now')):
        v = [dim(xy(q, n, g)[0], 60, 500) for q in D[g]]; A[1].plot([i + dx] * len(v), v, 'o', ms=8, color=c, mec='white', label=l if i == 0 else None)
    A[1].plot(i + .22, STARS[g], 'D', ms=9, color=INK, mec='white', label='measured, young stars (Odekon 2008)' if i == 0 else None)
    if g in REGIONS: A[1].errorbar(i + .32, REGIONS[g][0], REGIONS[g][1], fmt='s', ms=9, color=INK, mec='white', label='measured, 617 bright regions (Sanchez+2010)')
A[1].set_xticks(range(4), [NAMES[g] for g in G]); A[1].set_ylim(.5, 2.4); A[1].legend(frameon=False, loc='upper right', fontsize=9.5)
style(A[2], 'Closer births are closer in time', 'separation (pc)', 'mean age difference (Myr), births of 0-60 Myr'); e = np.geomspace(15, 1500, 11); m2 = np.sqrt(e[1:] * e[:-1])
for D, c, l in ((old, '#9a9a9a', 'LMC, first pass'), (new, COL['lmc'], 'LMC, now')):
    v = []
    for q in D['lmc']:
        c0 = np.array(q['births'], float) if 'births' in q else None
        if c0 is not None and len(c0): v.append(ages(c0[:, :2] * 1000 * q['kpc'], c0[:, 2], e))
    if v: band(A[2], m2, v, c, l)
A[2].plot(m2, 3.3 * m2 ** .33, color=INK, ls=(0, (6, 3)), lw=1.5, label='measured, LMC clusters:\n3.3 S^0.33 (Efremov & Elmegreen 1998)'); A[2].legend(frameon=False, fontsize=9.5)
R = [np.array(q['regions'], float) for q in new['grand_spiral']]; ring = lambda q, r: (lambda k: (k > 4.5) & (k < 7))(np.hypot(r[:, 0], r[:, 1]) * q['kpc']); R = [r[ring(q, r) & (r[:, 3] > 1e35)] for q, r in zip(new['grand_spiral'], R)]; t = np.linspace(0, 12, 9); tm = .5 * (t[1:] + t[:-1])
def run(col, fn=np.median): return [[fn(r[(r[:, 5] >= a) & (r[:, 5] < b), col]) if ((r[:, 5] >= a) & (r[:, 5] < b)).sum() > 8 else np.nan for a, b in zip(t[:-1], t[1:])] for r in R]
style(A[3], 'Across an arm: older regions lie downstream', 'age of the region (Myr)', 'distance downstream of its birthplace (pc)', False, False); band(A[3], tm, run(13), COL['grand_spiral'], 'Grand spiral, median'); A[3].legend(frameon=False)
b = np.array([-100, 25, 75, 200, 500, 1500.]); names = ['at the\ncrest', '25-75', '75-200', '200-500', '500-1500']
style(A[4], 'Across an arm: size', 'distance downstream (pc)', 'median radius (pc)', False, False); style(A[5], 'Across an arm: density', 'distance downstream (pc)', 'median n_e (per cm3)', False)
for ax, col in ((A[4], 4), (A[5], 8)):
    v = [[np.median(r[(r[:, 13] >= p) & (r[:, 13] < q), col]) if ((r[:, 13] >= p) & (r[:, 13] < q)).sum() > 8 else np.nan for p, q in zip(b[:-1], b[1:])] for r in R]; band(ax, np.arange(5), v, COL['grand_spiral'], '4.5 to 7 kpc from the middle', marker='o', ms=8); ax.set_xticks(range(5), names); ax.legend(frameon=False)
f.suptitle('How regions gather, and how they age across an arm (bands: spread between seeds)', x=.012, ha='left', fontsize=17, weight='bold'); f.tight_layout(rect=(0, 0, 1, .965), w_pad=2.5, h_pad=2.5); f.savefig(out, dpi=100, facecolor='white'); print(out)
