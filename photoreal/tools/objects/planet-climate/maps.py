"""Map sheet of a finished world: warmth, wind, rain, rivers, cover in two seasons. Same scales on every world.   python3 maps.py WORLD OUT.png"""
import sys, re, subprocess
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap as L, TwoSlopeNorm, LogNorm
from PIL import Image
from look import load, flat
INK, SOFT, PAPER = '#1f2328', '#6a7078', '#fbfbf9'
BLUE = L.from_list('b', ['#f1f4f7', '#c3d8ea', '#86b3d9', '#4486bf', '#1c5a94', '#0b2f57']); HEAT = L.from_list('h', ['#12365f', '#3f7fb8', '#a9c8e0', '#ececea', '#f0bfa3', '#cf6a43', '#7d2416']); TEAL = L.from_list('t', ['#f3f5f4', '#bcd9d4', '#74b1a9', '#2f7d76', '#0f4743'])
def main(w, out):
    p = f'out/{w}'; area = load(p, 'area'); c = area.size; n = int((c / 6) ** .5); W = 1440; ix = flat(n, W); d = load(p, 'dir', (c, 3)); sea = load(p, 'sea') > .5; t = load(p, 't', (12, c)) - 273.15; r = load(p, 'rain', (12, c)) * 86400 * 365.25; u = load(p, 'wind', (12, c, 3)); q = load(p, 'q'); m = int((q.size / 6) ** .5); fx = flat(m, W); h = load(p, 'land')[:q.size]
    for k, mo in (('s', 3.5), ('w', 9.5)): subprocess.run(['target/release/planet-climate', 'sheet', w, '--land', f'{p}/land.f32', '--month', str(mo), '--out', f'{p}/{k}', '--w', str(W)], stdout=subprocess.DEVNULL, check=True)
    land = (h > 0)[fx]; ext = (-180, 180, -90, 90); east = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], -1); east /= np.linalg.norm(east, axis=1)[:, None] + 1e-9; north = np.cross(d, east)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK, 'axes.edgecolor': '#d5d8db', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT}); f, ax = plt.subplots(3, 2, figsize=(20, 15.6), facecolor=PAPER)
    def pic(a, x, cm, norm, title, unit): i = a.imshow(x, cmap=cm, norm=norm, extent=ext, interpolation='bilinear'); a.contour(land[::-1], [.5], colors=INK, linewidths=.6, extent=ext); a.set_title(title, loc='left', fontsize=14, fontweight='bold'); b = plt.colorbar(i, ax=a, shrink=.78, pad=.012, extend='both' if unit == 'C' else 'max'); b.outline.set_visible(False); b.set_label(unit)
    T = plt.Normalize; pic(ax[0, 0], t.mean(0)[ix], HEAT, TwoSlopeNorm(0, -50, 35), 'Warmth at the ground, mean of the year', 'C'); sp = np.linalg.norm(u.mean(0), axis=1); mo = 3; sp = np.linalg.norm(u[mo], axis=1)
    pic(ax[0, 1], sp[ix], TEAL, T(0, 14), 'Wind near the ground, northern summer' if w != 'eyeball' else 'Wind near the ground (star overhead at 0, 0)', 'm/s'); X, Y = np.meshgrid(np.linspace(-174, 174, 48), np.linspace(-82, 82, 23)); j = ix[np.clip(((90 - Y) / 180 * W / 2).astype(int), 0, W // 2 - 1), np.clip(((X + 180) / 360 * W).astype(int), 0, W - 1)]; v = u[mo][j]; e, no = (v * east[j]).sum(-1), (v * north[j]).sum(-1); l = np.hypot(e, no) + 1e-6; g = np.minimum(l, 9) / l; ax[0, 1].quiver(X, Y, e * g, no * g, scale=330, width=.0011, color=INK)
    pic(ax[1, 0], r.mean(0)[ix], BLUE, T(0, 3000), 'Rain and snow in a year', 'mm of water'); Q = np.maximum(q, 1)
    from scipy.ndimage import maximum_filter as mx
    z = np.where(land, mx(np.where(land, Q[fx], 0), 3), np.nan); pic(ax[1, 1], z, BLUE, LogNorm(100, 1e5), 'Rivers: mean flow', 'm3/s')
    for k, (s, nm) in enumerate((('s', 'northern summer'), ('w', 'northern winter'))): a = ax[2, k]; a.imshow(np.asarray(Image.open(f'{p}/{s}.ppm')), extent=ext); b = plt.colorbar(plt.cm.ScalarMappable(cmap=BLUE), ax=a, shrink=.78, pad=.012, extend='max'); b.ax.set_visible(False); a.set_title(f'Ground as the eye would see it without cloud, {nm}' if w != 'eyeball' else ('Ground as the eye would see it without cloud' if k == 0 else 'The same, half a round later: nothing has changed'), loc='left', fontsize=14, fontweight='bold')
    for a in ax.ravel(): a.set_xticks(range(-180, 181, 60)); a.set_yticks(range(-90, 91, 30)); a.tick_params(length=0); [s.set_visible(False) for s in a.spines.values()]
    log = open(f'{p}/log').read() if w != 'earth' else ''; g = re.search(r'sea: up ([\d.]+) down ([\d.]+) \| land: down ([\d.]+) up ([\d.]+) runs off ([\d.]+) \| ice grows ([\d.-]+)', log); k = re.search(r'handed over ([\d.]+) = to the sea ([\d.]+) \+ dried in lakes ([\d.]+)', log); s = ''
    if g and k: s = f'Water in a year, 1000 km3. Rises from the sea {g[1]}, falls on it {g[2]}. Falls on land {g[3]}, rises from it {g[4]}, runs off {g[5]}, stays as ice {g[6]}. Rivers bring {k[2]} to the sea and {k[3]} dries up in lakes.'
    f.suptitle(w.capitalize(), x=.035, y=.988, ha='left', fontsize=24, fontweight='bold'); f.text(.035, .953, s, fontsize=13, color=SOFT); plt.tight_layout(rect=(.02, .005, 1, .95), h_pad=1.2); plt.savefig(out, dpi=100, facecolor=PAPER); print(out)
if __name__ == '__main__': main(*sys.argv[1:])
