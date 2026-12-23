"""Zonal means of the climate model beside measured ones (typed in, PRIOR), and maps. python3 climate.py DIR OUT.png"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d, out = sys.argv[1:3]; L = 9; m = np.fromfile(d + '/mean.f32', 'f4'); ny = m.size // (8 * L); nx = 2 * ny; m = m.reshape(ny, L, 8); lat = -90 + (np.arange(ny) + .5) * 180 / ny
sh = np.array([0, .10, .20, .32, .45, .58, .71, .83, .93, 1.]); p = 1000 * .5 * (sh[1:] + sh[:-1]); f = np.fromfile(d + '/hist.f32', 'f4').reshape(-1, 6, L, ny, nx)[-1]; rain = np.fromfile(d + '/now.f32', 'f4')[1:].reshape(-1, ny, nx)[1:3].sum(0)
fig, a = plt.subplots(3, 3, figsize=(17, 11)); a = a.ravel()
for i, (k, t, lv) in enumerate([(0, 'zonal wind m/s', np.arange(-50, 71, 5)), (2, 'temperature K', np.arange(190, 311, 10)), (3, 'relative humidity', np.arange(0, 1.05, .1))]):
    c = a[i].contourf(lat, p, m[:, :, k].T, lv, extend='both', cmap='RdBu_r' if i < 2 else 'Blues'); a[i].invert_yaxis(); a[i].set_title('mean ' + t); plt.colorbar(c, ax=a[i])
a[3].plot(lat, m[:, 0, 4] + m[:, 0, 5], label='model'); a[3].plot(lat, m[:, 0, 4], ':', label='convective'); a[3].plot([-90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 7, 10, 20, 30, 40, 50, 60, 70, 80, 90], [.3, .5, 1.4, 2.8, 3.2, 2.9, 2.1, 2.2, 3.6, 4.2, 6.2, 5.5, 2.3, 1.9, 2.5, 2.5, 1.9, 1.2, .7, .5], 'k--', label='Earth, GPCP-like (PRIOR)'); a[3].legend(); a[3].set_title('rain mm/day')
a[4].plot(lat, m[:, 0, 6] / 100); a[4].set_title('sea-level pressure hPa'); a[5].plot(lat, m[:, L - 1, 0]); a[5].plot([-90, -70, -65, -50, -35, -30, -15, 0, 15, 30, 40, 50, 60, 70, 90], [0, -2, 0, 7, 3, 0, -6, -2, -6, -1, 2, 3, 1, -1, 0], 'k--'); a[5].set_title('surface zonal wind')
ex = [-180, 180, -90, 90]; a[6].imshow(np.minimum(rain[::-1], 30), extent=ex, cmap='Blues'); a[6].set_title('rain now'); a[7].imshow(f[3, 7][::-1], extent=ex, cmap='turbo'); a[7].set_title('T low'); a[8].imshow(f[4, 5][::-1], extent=ex, cmap='viridis'); a[8].set_title('q at 640 hPa')
plt.tight_layout(); plt.savefig(out, dpi=70)
