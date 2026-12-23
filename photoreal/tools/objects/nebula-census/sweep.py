"""The census against age, gas share, size and mass of one spiral: python sweep.py DIR OUT.png   (DIR/<name>_<value>.json from dump.ts, two seeds each)"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from charts import INK, SOFT, style
from compare import med, near, seen, shells
d, out = sys.argv[1:3]; got = {}
for p in glob.glob(d + '/*.json'):
    k, v = os.path.basename(p)[:-5].split('_'); got.setdefault(k, {})[float(v)] = list(json.load(open(p)).values())[0]
COLS = [('age', 'age (Gyr)', False), ('gas', 'gas share of stars and gas', True), ('size', 'size against the usual', True), ('mass', 'stars (Msun)', True)]
def row(g):
    o = seen(g, 5, 1e35); big = o[o[:, 2] > 1e36] if len(o) else o; s = shells(g)
    return dict(sfr=g['sfr'], n=len(o), top=near(g), size=2 * med(big[:, 3]) if len(big) else np.nan, dig=g['diffuse'], snr=len(s) if len(s) else 0, wr=g['wr'], ia=g['ia'], cc=g['cc'], pn=g['pn'])
R = {k: {v: [row(g) for g in gs] for v, gs in got[k].items()} for k in got}
ROWS = [('Star formation', (('sfr', 'Msun/yr', '#257de0'),), True), ('Regions above 1e35 erg/s', (('n', '', '#257de0'),), True), ('Brightest 370 pc, H-alpha (erg/s)', (('top', '', '#257de0'),), True),
        ('Median diameter above 1e36 erg/s (pc)', (('size', '', '#257de0'),), False), ('Remnants, Wolf-Rayet stars, planetary nebulae', (('snr', 'optical remnants', '#d1477a'), ('wr', 'Wolf-Rayet stars', '#8a5cd6'), ('pn', 'planetary nebulae', '#00a37f')), True),
        ('Explosions a century', (('cc', 'core collapse', '#257de0'), ('ia', 'Type Ia', '#f47230')), True)]
f, A = plt.subplots(len(ROWS), 4, figsize=(20, 23), sharey='row')
for i, (title, items, log) in enumerate(ROWS):
    for j, (k, lab, lx) in enumerate(COLS):
        ax = A[i, j]; x = np.array(sorted(R.get(k, {}))); u = 10 ** x if k == 'mass' else x; style(ax, title if j == 0 else '', lab if i == len(ROWS) - 1 else '', '', lx, log)
        for c, n, col in items:
            y = np.array([[r[c] or np.nan for r in R[k][v]] for v in x], float)
            if len(x): ax.fill_between(u, np.nanmin(y, 1), np.nanmax(y, 1), color=col, alpha=.18, lw=0); ax.plot(u, np.nanmean(y, 1), color=col, lw=2.2, marker='o', ms=7, mec='white', label=n or None)
        if lx and k != 'mass': ax.set_xticks(x, [f'{v:g}' for v in x]); ax.minorticks_off()
        if len(items) > 1 and j == 0: ax.legend(frameon=False, fontsize=10)
        if i == 0: ax.text(0, 1.22, {'age': 'Growing older: gas turns to stars over 5 Gyr', 'gas': 'More gas, same stars (3e10 Msun)', 'size': 'Wider, same stars, gas and rate', 'mass': 'Heavier, usual gas and size'}[k], transform=ax.transAxes, fontsize=14, weight='bold', color=INK)
f.suptitle('How the census changes with a galaxy (bands: two seeds)', x=.012, ha='left', fontsize=19, weight='bold'); f.tight_layout(rect=(0, 0, 1, .97), h_pad=2.2, w_pad=1.6); f.savefig(out, dpi=90, facecolor='white')
for k in R:
    for v in sorted(R[k]): print(k, v, {c: float(f'{np.nanmean([r[c] for r in R[k][v]]):.3g}') for c in R[k][v][0]})
