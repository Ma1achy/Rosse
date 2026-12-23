"""Curves, one page per galaxy, and one page over all: python charts.py DIR OUT [galaxy,...]   (DIR as for compare.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from compare import HA, SURVEY, load, seen, shells
INK, SOFT, GRID = '#191919', '#666666', '#e4e4e4'
SETS = (('before-octree-base', 'Before: octree-base', '#00b894'), ('before-variety', 'Before: variety', '#f47230'), ('after', 'Census (seeds: band)', '#257de0'))
plt.rcParams.update({'font.size': 11, 'axes.edgecolor': GRID, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
NAMES = dict(milky_way='Milky Way', m31='M31', m33='M33', lmc='LMC', smc='SMC', grand_spiral='Grand spiral', flocculent='Flocculent spiral', barred='Barred spiral', lenticular='Lenticular', elliptical='Dead elliptical', starburst_dwarf='Starburst dwarf', merger='Merger (long tails)')
# Observed: (slope, error, fitted above), brightest region, number of regions (limit), remnants (number, median diameter), size e-fold. Sources in docs/objects/nebula-census.md.
SEEN = {'milky_way': dict(slope=(1.75, .01, 1.4e36), number=(8400, 3e35, 'WISE, with candidates')), 'm31': dict(slope=(2.52, .07, 10 ** 36.7), top=2.2e38, number=(3691, 1e34, 'Azimlu+2011'), snr=(156, 48)),
        'm33': dict(slope=(2.40, .15, 10 ** 36.8), top=4e39, number=(2338, 3e34, 'Hodge+1999, incomplete'), snr=(217, 44), efold=32), 'lmc': dict(slope=(1.75, .15, 1e37), top=5.1e39, snr=(59, 39)), 'smc': dict(slope=(1.88, .09, 1e37))}

def style(ax, t, x, y, lx=True, ly=True):
    ax.set_title(t); ax.set_xlabel(x); ax.set_ylabel(y); ax.grid(True, color=GRID, lw=.7); ax.set_axisbelow(True); ax.tick_params(length=0, which='both')
    if lx: ax.set_xscale('log')
    if ly: ax.set_yscale('log')
def curves(ax, data, fn, x):
    for (stem, lab, col) in SETS:
        y = [fn(g) for g in data[stem]]; y = np.array([v for v in y if v is not None], float)
        if not len(y): continue
        y[y <= 0] = np.nan
        if len(y) > 1: ax.fill_between(x, np.nanmin(y, 0), np.nanmax(y, 0), color=col, alpha=.22, lw=0)
        ax.plot(x, np.nanmedian(y, 0), color=col, lw=2, label=lab)
above = lambda v, x: np.array([(v > a).sum() for a in x], float)
def running(d, v, x):
    out = []
    for a, b in zip(x[:-1], x[1:]): k = (d >= a) & (d < b); out.append(np.median(v[k]) if k.sum() > 4 else np.nan)
    return np.array(out + [np.nan])
def dens(o): return np.sqrt(3 * o[:, 2] / HA / (4 * np.pi * 2.59e-13 * (o[:, 3] * 3.0857e18) ** 3))
def page(name, data, out):
    res, lmin, _ = SURVEY.get(name, (5, 1e35, 1e37)); obs = SEEN.get(name, {}); cache = {}
    def cat(g):
        if id(g) not in cache: cache[id(g)] = seen(g, res, lmin)
        return cache[id(g)]
    f, A = plt.subplots(2, 3, figsize=(17, 10)); A = A.ravel(); L = np.logspace(34, 41, 141); D = np.logspace(.3, 3, 90); has = any(len(cat(g)) for g in data['after'])
    style(A[0], 'Luminosity function', 'H-alpha luminosity L (erg/s)', 'regions brighter than L')
    style(A[1], 'Sizes', 'diameter D (pc)', 'regions wider than D'); style(A[2], 'Brightness and size', 'diameter (pc)', 'median H-alpha (erg/s)'); style(A[3], 'Density and size', 'diameter (pc)', 'median n_e (per cm3)')
    style(A[4], 'Height above the plane', 'height (pc)', 'share of regions higher', lx=False); style(A[5], 'Optical remnants', 'diameter (pc)', 'remnants wider than D', ly=False)
    if has:
        curves(A[0], data, lambda g: above(cat(g)[:, 2], L) if len(cat(g)) else None, L); curves(A[1], data, lambda g: above(2 * cat(g)[:, 3], D) if len(cat(g)) else None, D)
        curves(A[2], data, lambda g: running(2 * cat(g)[:, 3], cat(g)[:, 2], D[::6]) if len(cat(g)) else None, D[::6]); curves(A[3], data, lambda g: running(2 * cat(g)[:, 3], dens(cat(g)), D[::6]) if len(cat(g)) else None, D[::6])
        z = np.linspace(0, 250, 60); curves(A[4], data, lambda g: above(np.abs(cat(g)[:, 5] - np.median(cat(g)[:, 5])), z) / len(cat(g)) if len(cat(g)) else None, z)
        A[0].set_ylim(.7, None); A[1].set_ylim(.7, None); A[4].set_ylim(5e-3, 1.1)
        A[3].plot(D, 630 / D, color=INK, ls=(0, (5, 3)), lw=1.4); A[3].text(.42, .72, 'Galactic law, n D = 630\n(Hunt & Hirashita 2009)', fontsize=9.5, transform=A[3].transAxes)
        if name == 'milky_way': A[4].plot(z, np.exp(-z / 30), color=INK, ls=(0, (5, 3)), lw=1.4); A[4].text(100, .045, 'scale height 30 pc\n(Anderson+2019)', fontsize=9.5)
    else:
        for a in A[:5]: a.text(.5, .5, 'no star-forming region', transform=a.transAxes, ha='center', color=SOFT)
    if 'slope' in obs:
        s, e, lo = obs['slope']; o = cat(data['after'][0]); N0 = (o[:, 2] > lo).sum(); k = L[(L >= lo) & (N0 * (L / lo) ** (1 - s) > .7)]
        A[0].plot(k, N0 * (k / lo) ** (1 - s), color=INK, ls=(0, (5, 3)), lw=1.6); i = len(k) // 3
        A[0].annotate(f'measured slope {s} ± {e}\n(height set to ours)', (k[i], N0 * (k[i] / lo) ** (1 - s)), xytext=(.05, .16), textcoords='axes fraction', fontsize=9.5, arrowprops=dict(arrowstyle='-', color=SOFT))
    if 'top' in obs: A[0].plot(obs['top'], 1, 'D', ms=9, color=INK, mec='white', mew=2); A[0].annotate('brightest\nmeasured', (obs['top'], 1), xytext=(8, 10), textcoords='offset points', fontsize=9.5)
    if 'number' in obs: n, l, t = obs['number']; A[0].plot(l, n, 'o', ms=10, color=INK, mec='white', mew=2); A[0].annotate(f'{n} ({t})', (l, n), xytext=(12, -18), textcoords='offset points', fontsize=9.5)
    if 'efold' in obs: o = 2 * cat(data['after'][0])[:, 3]; k = D[(D > 30) & (D < 250)]; A[1].plot(k, (o > 30).sum() * np.exp(-(k - 30) / obs['efold']), color=INK, ls=(0, (5, 3)), lw=1.6); A[1].text(.05, .12, f"measured e-fold {obs['efold']} pc\n(height set to ours)", transform=A[1].transAxes, fontsize=9.5)
    curves(A[5], data, lambda g: above(2 * shells(g)[:, 4], D) if 'shells' in g and len(g['shells']) and len(shells(g)) else None, D)
    if 'snr' in obs: n, d = obs['snr']; A[5].plot(d, n / 2, 'o', ms=10, color=INK, mec='white', mew=2); A[5].annotate(f'measured: {n} known,\nhalf wider than {d} pc', (d, n / 2), xytext=(16, 14), textcoords='offset points', fontsize=9.5)
    A[5].set_xlim(4, 300)
    h, l = A[0].get_legend_handles_labels() if has else A[5].get_legend_handles_labels()
    f.legend(h, l, loc='upper right', ncol=3, frameon=False, bbox_to_anchor=(.99, .985)); x = data['after'][0]
    f.suptitle(f"{NAMES[name]}: star formation {x['sfr']:.2g} Msun/yr, stars {x['stars']:.1e} Msun", x=.012, y=.985, ha='left', fontsize=16, weight='bold')
    f.text(.012, .905, f"Ours seen as the survey sees: regions within {res} pc on the sky are one, H-alpha above {lmin:.0e} erg/s, emission measure above 20.\nDiffuse share: census {np.mean([g['diffuse'] for g in data['after']]):.2f}. "
           + f"Planetary nebulae {x['pn']}, Type Ia {x['ia']:.2f} and core collapses {x['cc']:.2f} a century, Wolf-Rayet stars {x['wr']}.", color=SOFT, fontsize=10.5)
    f.tight_layout(rect=(0, 0, 1, .9), h_pad=2.5, w_pad=2); f.savefig(f'{out}/curves-{name}.png', dpi=100, facecolor='white'); plt.close(f)
def overall(all_, out):
    f, A = plt.subplots(2, 2, figsize=(16, 12)); A = A.ravel()
    style(A[0], 'Brightest region against star formation', 'star formation (Msun/yr)', 'H-alpha of the brightest region (erg/s)'); style(A[1], 'Remnants against star formation', 'star formation (Msun/yr)', 'optical remnants')
    style(A[2], 'Wolf-Rayet stars against star formation', 'star formation (Msun/yr)', 'Wolf-Rayet stars'); style(A[3], 'Diffuse share of H-alpha', 'star formation (Msun/yr)', 'share outside regions', ly=False); A[3].set_ylim(0, 1)
    sfr = {n: all_['after'][n][0]['sfr'] for n in all_['after']}
    for stem, lab, col in SETS[1:]:
        first = True
        for n, gs in all_[stem].items():
            if sfr.get(n, 0) <= 0: continue
            top = [max(seen(g, *SURVEY.get(n, (5, 1e35))[:2])[:, 2]) for g in gs]; m = dict(marker='o', ms=8, ls='', color=col, mec='white', mew=1.2, label=lab.split(' (')[0] if first else None); first = False
            A[0].plot([sfr[n]] * len(top), top, **m); A[1].plot([sfr[n]] * len(gs), [len(shells(g)) for g in gs], **m); A[3].plot([sfr[n]] * len(gs), [g['diffuse'] for g in gs], **m)
            if stem == 'after':
                A[2].plot([sfr[n]] * len(gs), [g['wr'] for g in gs], **m); A[2].annotate(NAMES[n], (sfr[n], gs[0]['wr']), xytext=(9, -11), textcoords='offset points', fontsize=9, color=SOFT)
    D = dict(marker='D', ms=9, ls='', color=INK, mec='white', mew=1.5)
    for i, (a, pts) in enumerate(((A[0], dict(m31=2.2e38, m33=4e39, lmc=5.1e39)), (A[1], dict(m31=156, m33=217, lmc=59)), (A[2], dict(m33=206, lmc=154, smc=12, m31=154)), (A[3], dict(m31=.4, m33=.4)))):
        for j, (n, v) in enumerate(pts.items()): a.plot(sfr[n], v, label='Measured' if j == 0 else None, **D); a.annotate(NAMES[n], (sfr[n], v), xytext=(-9, 7), ha='right', textcoords='offset points', fontsize=10)
        a.legend(frameon=False, loc='upper left' if i < 3 else 'upper right')
    f.suptitle('All twelve galaxies: one set of laws, no tuning per galaxy', x=.012, ha='left', fontsize=16, weight='bold'); f.tight_layout(rect=(0, 0, 1, .965)); f.savefig(f'{out}/curves-all.png', dpi=100, facecolor='white')
def place(all_, out):
    """Where regions are: arms, clouds, clustering, metals (grand spiral and M33)."""
    f, A = plt.subplots(2, 2, figsize=(16, 12)); A = A.ravel()
    style(A[0], 'Distance from the birth cloud against age', 'age (Myr)', 'median distance (pc)', False, False); style(A[1], 'Clustering of regions', 'separation (pc)', 'pairs over a random disc'); style(A[2], 'Closeness to the arm crest', 'nearness to crest (0 between arms, 1 on it)', 'share of regions', False, False); style(A[3], 'Brightest tenth against metals', '[O/H]', 'H-alpha (erg/s)', False)
    for n, col in (('grand_spiral', '#257de0'), ('flocculent', '#f47230'), ('m33', '#00b894')):
        r = np.array(all_['after'][n][0]['regions'], float); pc = 1000 * all_['after'][n][0]['kpc']; t = np.linspace(0, 12, 13)
        A[0].plot(t[:-1] + .5, running(r[:, 5], r[:, 9], t)[:-1], color=col, lw=2, label=NAMES[n])
        b = r[np.argsort(-r[:, 3])][:3000]; from scipy.spatial import cKDTree
        rng = np.random.default_rng(1); s = np.logspace(1, 3.5, 16); rad = np.hypot(b[:, 0], b[:, 1]) * pc; x = np.c_[b[:, 0], b[:, 1]] * pc; k = 6; ph = rng.uniform(0, 2 * np.pi, (k, len(b))); R = rng.permuted(np.tile(rad, (k, 1)), axis=1)
        dd = np.diff(cKDTree(x).count_neighbors(cKDTree(x), s).astype(float)); rr = np.mean([np.diff(cKDTree(np.c_[R[i] * np.cos(ph[i]), R[i] * np.sin(ph[i])]).count_neighbors(cKDTree(np.c_[R[i] * np.cos(ph[i]), R[i] * np.sin(ph[i])]), s).astype(float)) for i in range(k)], 0)
        A[1].plot(np.sqrt(s[:-1] * s[1:]), np.where((dd > 0) & (rr > 3), dd / np.maximum(rr, 1), np.nan), color=col, lw=2, label=NAMES[n])
        h, e = np.histogram(r[:, 10], np.linspace(0, 1, 11), weights=r[:, 3]); A[2].stairs(h / h.sum(), e, color=col, lw=2, label=NAMES[n])
        z = np.linspace(r[:, 11].min(), r[:, 11].max(), 9); y = [np.percentile(r[(r[:, 11] >= a) & (r[:, 11] < b_), 3], 90) if ((r[:, 11] >= a) & (r[:, 11] < b_)).sum() > 20 else np.nan for a, b_ in zip(z[:-1], z[1:])]; A[3].plot(.5 * (z[:-1] + z[1:]), y, color=col, lw=2, marker='o', ms=7, label=NAMES[n])
    A[2].set_ylabel('share of H-alpha'); A[1].axhline(1, color=SOFT, lw=1)
    for a in A: a.legend(frameon=False)
    f.suptitle('Where the regions are', x=.012, ha='left', fontsize=16, weight='bold'); f.tight_layout(rect=(0, 0, 1, .965)); f.savefig(f'{out}/curves-place.png', dpi=100, facecolor='white')
if __name__ == '__main__':
    d, out = sys.argv[1:3]; all_ = {s[0]: load(d, s[0]) for s in SETS}
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else []): page(n, {s: all_[s].get(n, []) for s in all_}, out)
    if len(sys.argv) <= 3: overall(all_, out); place(all_, out)
