"""Maps and a section of a haze field. python3 fieldview.py FIELD.f32 OUT.png TOPKM"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a = np.fromfile(sys.argv[1], '<f4'); w, h, nz = a[:3].astype(int); top = float(sys.argv[3]); m = a[3:3 + 6 * w * h].reshape(6, h, w); sec = a[3 + 6 * w * h:].reshape(200, 1024)
f, ax = plt.subplots(4, 2, figsize=(20, 20)); names = (sys.argv[4].split(',') if len(sys.argv) > 4 else ['droplets', 'salt and ice', 'dust', 'smoke']) + ['tropopause, m', 'brightness below']
for i in range(6):
    v = m[i]; k = ax.flat[i].imshow(v, extent=(-180, 180, -90, 90), cmap='magma' if i < 4 else 'viridis', vmax=max(np.percentile(v, 99.5), 1e-6) if i < 4 else None); ax.flat[i].set_title(f'{names[i]}: mean {v.mean():.3g}, most {v.max():.3g}'); plt.colorbar(k, ax=ax.flat[i], shrink=.6)
ax.flat[6].imshow(np.log10(np.maximum(sec[::-1] * 1e3, 1e-5)), extent=(-180, 180, 0, top), aspect='auto', cmap='magma', vmin=-4 if top > 200 else -4); ax.flat[6].set_title('section along the parallel of the site: log10 extinction per km'); ax.flat[7].imshow(np.log10(np.maximum(m[:4].sum(0), 1e-3)), extent=(-180, 180, -90, 90), cmap='magma'); ax.flat[7].set_title('log10 whole depth'); plt.tight_layout(); plt.savefig(sys.argv[2], dpi=60)
