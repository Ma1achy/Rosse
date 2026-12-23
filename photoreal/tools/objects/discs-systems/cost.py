"""How few steps, how small a table: error of cheaper settings against the reference. python cost.py"""
import math
import numpy as np
from transfer import Scene, Camera, slab_t, planck
from field import disc_params

F = disc_params(110, 62, 0.12, h100=9.5, flare=1.22, h_mm=0.10, r_mm=95, noise_amp=0.0, sharp=8, gaps=[(32, 5.0, .55, .10), (52, 7, .22, .03), (91, 7, .75, .2)])


def cams():
    for inc in (0, 52, 80, 89.3):
        a = math.radians(max(inc, .06)); yield inc, Camera((0, -2000 * math.sin(a), 2000 * math.cos(a)), fov=14, width=160, height=100)


def err(a, b):
    m = b > np.percentile(b, 30); e = np.abs(a[m] / b[m] - 1); return f'{100 * np.median(e):5.1f} /{100 * np.percentile(e, 95):5.0f}'


def temperature(M):
    T = M.T[:, :, 0, 0]; r, th = np.meshgrid(M.tr, M.tt, indexing='ij'); R, z = r * np.sin(th), r * np.cos(th); h = 9.5 * (R / 100)**1.22
    q = slab_t(R, z, h, 1.6)
    for lo, hi, n in ((0, .5, 'midplane'), (1, 3, '1-3 H'), (4, 7, '4-7 H')):
        for a, b in ((1, 10), (10, 100)): m = (np.abs(z) / h >= lo) & (np.abs(z) / h < hi) & (R > a) & (R < b); print(f'closed-form T / MC, {n}, {a}-{b} au: median {np.median(q[m] / T[m]):.2f}, 16-84 % {np.percentile(q[m] / T[m], 16):.2f}-{np.percentile(q[m] / T[m], 84):.2f}')


if __name__ == '__main__':
    V = Scene(F, 1.6, 4400, (0.545,), packets=500000, t_packets=60000); M = Scene(F, 1.6, 4400, (1250.0,), scat=False, t_packets=200000)
    for name, S in (('starlight at 0.545 um', V), ('1.25 mm glow', M)):
        print(name, ': error % median / worst 5 %, and mean steps per ray that meets the disc')
        for inc, c in cams():
            ref = S.render(c, 0.06)[0][..., 0]; row = []
            for f in (0.25, 0.5, 1.0, 2.0): I = S.render(c, f)[0][..., 0]; row.append(f'{err(I, ref)} in {S.steps[S.steps > 0].mean():4.0f}')
            print(f'  {inc:5} deg', ' | '.join(row))
    # Fewer cells for the multiply scattered field
    ms, mr, mt = V.ms, V.mr, V.mt; inc, c = list(cams())[1]; full = V.render(c)[0][..., 0]
    for k in (3, 6, 10):
        V.ms, V.mr, V.mt = ms[:, k // 2::k, k // 2::k], mr[k // 2::k], mt[k // 2::k]; print('scattered-light table', V.ms.shape[1:3], err(V.render(c)[0][..., 0], full))
    V.ms, V.mr, V.mt = np.where(np.arange(4) == 0, -99.0, 0) + 0 * ms, mr, mt; print('no multiple scattering', err(V.render(c)[0][..., 0], full), 'share of light', 1 - V.render(c)[0].sum() / full.sum())
    temperature(M)
