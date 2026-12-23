"""The edge against two judges, and drawn in log scale. python3 limb.py truth | python3 limb.py plot OUT.png
truth: same even air in this march and in the spectral Monte Carlo of ../planet-atmospheres (straight rays, all orders of scattering)."""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from dataclasses import replace
import numpy as np, airs, air as A, optics as O
HERE = os.path.dirname(os.path.abspath(__file__)); W_ = os.environ['W']; BIN = os.environ.get('EDGE', HERE + '/target/release/edge'); BANDS = [2, 4, 6, 8, 10, 14]
def ours(rec, *opt):
    t = subprocess.run([BIN, 'profile', f'{HERE}/shots/{rec}.rec', 'alt=410000', *opt], capture_output=True, text=True); return np.array([[float(x) for x in l.split()] for l in t.stdout.splitlines() if l[0] != '#'])
def truth(zs, el, bands, aod=.08, seconds=6.):
    import truth as T
    g, kinds, *_ = airs.earth(); w = replace(g, particles=[airs.part(0, kinds[0], aod, airs.low(1500., 0.))], ground=[[.5, .05]], name='limb'); R, rt = w.radius, w.radius + w.top; out = []
    # the star stands at `el` over the lowest point of each ray, square to the ray: every point of the ray sees it at nearly the same height
    s = np.array([np.sin(np.radians(el)), np.cos(np.radians(el)), 0.])
    for i in bands:
        L = A.W.layers(w, A.LAM[i], 200); row = []
        for z in zs:
            half = np.sqrt((rt - 50.)**2 - (R + z * 1e3)**2); o = np.array([R + z * 1e3, 0., -half]); d = np.array([[0., 0., 1.]]); a = v = 0; n = 0; import time; t0 = time.time()
            while time.time() - t0 < seconds / 4: t, e = T.radiance(w, A.LAM[i], o, d, s, 6000, 1 + 977 * n, L=L); a = a + t[0]; v = v + e[0]**2; n += 1
            row.append((a / n, np.sqrt(v) / n))
        out.append(np.array(row) / L.E * np.pi)
    return np.array(out)
if __name__ == '__main__':
    if sys.argv[1] == 'truth':
        zs = [3, 8, 14, 20, 30, 45, 60]; el = 40.; bands = [4, 8, 14]; T = truth(zs, el, bands)
        # a camera whose bearing is square to the star, its lowest points under a star of the same height: 20 degrees of arc ahead changes nothing across the line of sight
        p = ours('earth', 'pages=', 'clouds=0', 'shafts=0', 'nobend=1', 'below=0.05', 'even=0.08:0:0:0:1500', 'flat=0', 'lat=0', 'lon=0', 'az=0', f'sun={np.degrees(np.arcsin(min(1., np.sin(np.radians(el)) / (6371 / 6781)))):.3f}', 'saz=90')
        print('height km, then per band: truth, its noise %, ours over truth')
        for j, z in enumerate(zs): print(f'{z:4d} ', '   '.join(f'{A.LAM[b]:.3f}: {T[k, j, 0]:.3e} {100 * T[k, j, 1] / T[k, j, 0]:4.1f}% {np.interp(z, p[:, 0], p[:, 2 + BANDS.index(b)]) / T[k, j, 0]:.3f}' for k, b in enumerate(bands)))
    if sys.argv[1] == 'plot':
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        C = ['#257de0', '#f47230', '#00b894']; ink, soft = '#191919', '#666666'; base = ['pages=', 'clouds=0', 'shafts=0', 'sun=40', 'saz=90', 'az=0']
        P = {'over the dust plume': ours('earth', *base, 'x=2900000', 'y=-8200000'), 'over a clean sea': ours('earth', *base, 'x=6200000', 'y=-1500000'), 'over the storm belt': ours('earth', *base, 'x=-6500000', 'y=2300000')}
        # the edge of the last round: one haze for all places
        old = ours('earth', *base, 'even=0.08:0:0:0:1300'); f, ax = plt.subplots(1, 3, figsize=(16, 8.4), sharey=True, facecolor='white'); plt.rcParams.update({'font.size': 11})
        def frame(a, title): a.set_xscale('log'); a.set_ylim(0, 100); a.set_title(title, loc='left', color=ink, fontsize=12); a.grid(axis='both', color='#eeeeee', lw=.8); a.set_axisbelow(True); a.tick_params(colors=soft); [a.spines[k].set_visible(False) for k in ('top', 'right')]; [a.spines[k].set_color('#cccccc') for k in ('left', 'bottom')]
        for (n, p), c in zip(P.items(), C): ax[0].plot(p[:, 3], p[:, 0], color=c, lw=2, label=n)
        ax[0].plot(old[:, 3], old[:, 0], color='#9c9c9c', lw=2, ls=(0, (4, 3)), label='one haze everywhere (last round)'); frame(ax[0], 'Blue, 473 nm: brightness against height'); ax[0].set_xlim(1e-6, 1); ax[0].set_ylabel('height of the lowest point of the ray, km', color=soft); ax[0].set_xlabel('brightness, share of a white card (pi L / E)', color=soft); ax[0].legend(frameon=False, loc='upper right', labelcolor=ink)
        h = np.array([40., 90.]); ax[0].plot(4e-3 * np.exp(-(h - 32) / 6.6), h, color=soft, lw=1); ax[0].annotate('air alone thins\nby e every 6.6 km', (4e-3 * np.exp(-(52 - 32) / 6.6), 50), xytext=(-104, -8), textcoords='offset points', color=soft)
        for (n, p), c in zip(P.items(), C): ax[1].plot(p[:, 6], p[:, 0], color=c, lw=2)
        ax[1].plot(old[:, 6], old[:, 0], color='#9c9c9c', lw=2, ls=(0, (4, 3))); frame(ax[1], 'Orange, 605 nm, the lowest 35 km'); ax[1].set_ylim(0, 100); ax[1].set_xlim(1e-6, 1); ax[1].set_xlabel('brightness, share of a white card', color=soft)
        q = P['over the storm belt']
        for i, n, c in ((2, '429 nm', C[0]), (5, '561 nm', C[1]), (7, '693 nm', C[2])): ax[2].plot(q[:, i], q[:, 0], color=c, lw=2, label=n)
        frame(ax[2], 'Storm belt: three colours'); ax[2].set_xlim(1e-6, 1); ax[2].legend(frameon=False, loc='upper right', labelcolor=ink); ax[2].set_xlabel('brightness, share of a white card', color=soft)
        ax[1].set_title('Orange, 605 nm: where haze sheets show', loc='left', color=ink, fontsize=12); plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110)
        for n, p in P.items(): k = p[:, 1] > 0; b, z = p[k, 3], p[k, 0]; s = np.polyfit(z[(z > 40) & (z < 80)], np.log(b[(z > 40) & (z < 80)]), 1)[0]; print(f'{n}: knee (half of the most, blue) {z[np.argmax(b < b.max() / 2) if (b < b.max() / 2).any() else 0]:.1f} km; red {z[np.argmax(p[k, 7] < p[k, 7].max() / 2)]:.1f} km; falls by e every {-1 / s:.2f} km from 40 to 80 km; light at 60 km / at 5 km {np.interp(60, z, b) / np.interp(5, z, b):.1e}')
