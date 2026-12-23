"""plots.py <out dir>: error against rays from real-*-place.json. One frame: ray spacing 8, 4, 2, 1 px. Held: sixteen frames at 4, 2, 1 px."""
import sys, os, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, scene as S
C = dict(A='#257de0', B='#f47230', C='#00b894', F='#f2a600', H='#ee7fac'); L = dict(A='A today', B='B aimed rays', C='C spread rays', F='F split blur', H='H small spot, shared finish'); INK, SUB = '#191919', '#666666'
V = [v for v in ('sun', 'disc', 'edge', 'face') if os.path.exists(f'{S.D}/real-{v}-place.json')]; TITLE = dict(sun='near the Sun', disc='disc from inside', edge='edge-on', face='face-on')
def panel(ax, d, sp, runs):
    for v in 'BAFCH':
        k = [(fr / s ** 2, d.get(f'{sp} {v} None {s} {fr}')) for s, fr in runs]; k = [(x, 100 * y['rms']) for x, y in k if y]; ax.plot(*zip(*k), color=C[v], lw=2, marker='osD^v'['ABCFH'.index(v)], ms=6, mec='white', mew=1, label=L[v])
    ax.set_xscale('log', base=2); ax.set_yscale('log'); ax.grid(True, color='#e6e6e6', lw=.8); ax.tick_params(colors=SUB, labelsize=11); [ax.spines[q].set_visible(False) for q in ('top', 'right')]; [ax.spines[q].set_color('#cccccc') for q in ('left', 'bottom')]; ax.set_yticks([1, 2, 5, 10, 20, 50], ['1%', '2%', '5%', '10%', '20%', '50%']); ax.minorticks_off()
def figure(sp, name, f):
    fig, ax = plt.subplots(2, len(V), figsize=(4.6 * len(V), 8.6), squeeze=False, sharey='col')
    for i, v in enumerate(V):
        d = json.load(open(f'{S.D}/real-{v}-place.json')); panel(ax[0][i], d, sp, [(8, 1), (4, 1), (2, 1), (1, 1)]); panel(ax[1][i], d, sp, [(4, 16), (2, 16), (1, 16)]); ax[0][i].set_title(TITLE[v], color=INK, fontsize=14, loc='left')
        ax[0][i].set_xticks([1 / 64, 1 / 16, 1 / 4, 1], ['1/64', '1/16', '1/4\n(today)', '1']); ax[1][i].set_xticks([1, 4, 16], ['1', '4\n(today)', '16'])
    for j, t in enumerate(('one frame', 'held, sixteen frames')): ax[j][0].set_ylabel(f'{t}\nerror, % of mean light', color=INK, fontsize=12); [a.set_xlabel('rays a pixel', color=SUB, fontsize=11) for a in ax[j]]
    h, l = ax[0][0].get_legend_handles_labels(); o = [l.index(L[k]) for k in 'ABCFH']; fig.legend([h[q] for q in o], [l[q] for q in o], loc='upper left', bbox_to_anchor=(.03, .945), ncol=5, frameon=False, fontsize=12, labelcolor=INK); fig.suptitle(f'Error against rays, {name}', x=.035, y=.985, ha='left', color=INK, fontsize=17); fig.tight_layout(rect=(0, 0, 1, .91)); fig.savefig(f, dpi=120, facecolor='white'); print(f)
if __name__ == '__main__':
    for sp, n in dict(hst='Hubble, whole galaxy on a 3024 px screen (spread 1.2 to 2.5 px)', ideal='ideal camera, same view (1.2 to 2.2 px)', hstclose='Hubble, 2.2 times closer (2.5 to 5.5 px)', sdss='SDSS at its own pixel (3.2 to 3.5 px)').items(): figure(sp, n, f'{sys.argv[1]}/curves-{sp}.png')
