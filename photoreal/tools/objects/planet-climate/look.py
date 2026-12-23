"""Maps of one climate run, and on Earth the comparison with measured maps.   python3 look.py RUN_DIR OUT.png [REF.npz]"""
import sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
M = 12
def load(p, k, w=None): a = np.fromfile(f'{p}/{k}.f32', '<f4'); return a.reshape(w) if w else a
def flat(n, W=720):
    lon, lat = np.meshgrid((np.arange(W) + .5) / W * 2 * np.pi - np.pi, np.pi / 2 - (np.arange(W // 2) + .5) / (W // 2) * np.pi); d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1); a = np.abs(d); k = a.argmax(-1); t = lambda i: np.take_along_axis(d, ((k + i) % 3)[..., None], -1)[..., 0]
    f = 2 * k + (t(0) < 0); q = lambda x: np.clip(((np.arctan(x) * 4 / np.pi + 1) / 2 * n).astype(int), 0, n - 1); return f * n * n + q(t(2) / np.abs(t(0))) * n + q(t(1) / np.abs(t(0)))
def main(p, out, ref=None):
    area = load(p, 'area'); c = area.size; n = int((c / 6) ** .5); ix = flat(n); sea = load(p, 'sea') > .5; h = load(p, 'h'); d = load(p, 'dir', (c, 3)); lat = np.degrees(np.arcsin(d[:, 2]))
    t, rain, pet, hum, cl, vap, ev = (load(p, k, (M, c)) for k in ('t', 'rain', 'pet', 'hum', 'cloud', 'vap', 'evap')); u = load(p, 'wind', (M, c, 3)); Y = 86400 * 365.25; R = rain.mean(0) * Y; T = t.mean(0) - 273.15
    av = lambda x, w=None: np.average(x, weights=area if w is None else area * w); east = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], -1); east /= np.linalg.norm(east, axis=1)[:, None]; north = np.cross(d, east)
    print(f'mean T {av(T):.2f} C (land {av(T, ~sea):.1f}), rain {av(R):.0f} mm/yr (land {av(R, ~sea):.0f}), cloud {av(cl.mean(0)):.2f}, vapour {av(vap.mean(0)):.1f} kg/m2, possible evaporation on land {av(pet.mean(0) * Y, ~sea):.0f}, snow+ice > 0 all year {av((load(p,"ice") > 20) * 1.):.3f}')
    if ref:
        q = dict(np.load(ref)); k = int((q['sea'].size / c) ** .5); q = {a: b.reshape(6, n, k, n, k).mean((2, 4)).ravel() for a, b in q.items()}; To, Ro = q['temp'] - 273.15, q['rain']; print(f'measured: mean T {av(To):.2f} (land {av(To, ~sea):.1f}), rain {av(Ro):.0f} (land {av(Ro, ~sea):.0f}), vapour {av(q["vap"]):.1f}'); z = lambda x, w=None: [av(x[s], None if w is None else w[s]) if 0 else np.average(x[s], weights=area[s] * (1 if w is None else w[s] + 1e-9)) for s in B]; B = [(lat >= a) & (lat < a + 10) for a in range(-90, 90, 10)]
        print('lat     T  Tref | rain  ref | land rain ref | u10  hum'); U = (u * east[None]).sum(-1).mean(0)
        for a, r in zip(range(-90, 90, 10), zip(z(T), z(To), z(R), z(Ro), z(R, ~sea), z(Ro, ~sea), z(U), z(hum.mean(0)))): print(f'{a+5:4d} {r[0]:6.1f} {r[1]:6.1f} | {r[2]:5.0f} {r[3]:5.0f} | {r[4]:5.0f} {r[5]:5.0f} | {r[6]:5.1f} {r[7]:.2f}')
        cc = lambda a, b, w: np.cov(a[w], b[w], aweights=area[w])[0, 1] / np.sqrt(np.cov(a[w], aweights=area[w]) * np.cov(b[w], aweights=area[w])); L = ~sea; print(f'pattern match: T {cc(T, To, L | sea):.3f} rms {np.sqrt(av((T-To)**2)):.1f} K; rain all {cc(R, Ro, L | sea):.2f}, land {cc(np.sqrt(R), np.sqrt(Ro), L):.2f} (square roots)'); dry = lambda x: av((x < 250) * 1., L); print(f'land under 250 mm: {dry(R):.2f}, measured {dry(Ro):.2f}')
    if ref:
        P = rain * 86400 * 30.4; at = lambda lo, la: (d @ np.array([np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))])).argsort()[::-1][:9 if n > 90 else 4]
        print('places, rain made / measured (months under 30 mm): ' + ', '.join(f'{k} {P[:, at(a, b)].mean(1).sum():.0f}/{Ro[at(a, b)].mean():.0f} ({(P[:, at(a, b)].mean(1) < 30).sum()})' for k, a, b in [('Amazon', -62, -4), ('Congo', 22, 0), ('Borneo', 114, 1), ('Sahel', 5, 13), ('Sahara', 10, 24), ('Kalahari', 21, -24), ('Australia', 130, -25), ('India', 78, 20), ('SE China', 113, 27), ('SE US', -85, 34), ('Paris', 3, 48), ('Prairie', -103, 45), ('Moscow', 38, 56), ('Siberia', 100, 62), ('Pampas', -60, -33), ('Atacama', -69, -23)]))
    f, ax = plt.subplots(4, 2, figsize=(20, 21)); st = dict(extent=(-180, 180, -90, 90)); co = lambda a: a.contour(np.where(sea, 0, 1)[ix][::-1], [.5], colors='k', linewidths=.5, extent=(-180, 180, -90, 90))
    def pic(a, x, ti, cm, lo, hi): i = a.imshow(x[ix], cmap=cm, vmin=lo, vmax=hi, **st); a.set_title(ti); plt.colorbar(i, ax=a, shrink=.7); co(a)
    pic(ax[0, 0], T, 'yearly mean temperature, C', 'RdYlBu_r', -40, 32); pic(ax[0, 1], (To if ref else t[6] - t[0]), 'measured' if ref else 'month 7 less month 1, K', 'RdYlBu_r', *((-40, 32) if ref else (-40, 40)))
    pic(ax[1, 0], R, 'rain and snow, mm a year', 'YlGnBu', 0, 3000); pic(ax[1, 1], Ro if ref else hum.mean(0), 'measured' if ref else 'column humidity', 'YlGnBu', 0, 3000 if ref else 1)
    for k, m in ((0, 3), (1, 9)):
        pic(ax[2, k], t[m] - 273.15, f'month {m+1} (from northern spring): warmth and wind', 'RdYlBu_r', -40, 40); s = ix[8::16, 8::16]; x = np.linspace(-180, 180, 45, endpoint=False) + 4; y = np.linspace(90, -90, 23)[:-1] - 4; X, Yy = np.meshgrid(x, y); w = u[m]; ax[2, k].quiver(X, Yy, (w * east).sum(-1)[s][:len(y), :len(x)], (w * north).sum(-1)[s][:len(y), :len(x)], scale=350, width=.0012)
    pic(ax[3, 0], cl.mean(0), 'cloud', 'Greys_r', 0, 1); cur = load(p, 'cur', (c, 3)); pic(ax[3, 1], np.linalg.norm(cur, axis=1), 'sea currents, m/s', 'viridis', 0, .5); plt.tight_layout(); plt.savefig(out, dpi=70)
if __name__ == '__main__': main(*sys.argv[1:])
