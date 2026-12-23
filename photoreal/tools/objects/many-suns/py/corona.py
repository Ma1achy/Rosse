"""The Sun's outer gas as a map the eclipse pictures read: brightness over the disc's middle, white light and hydrogen red, +-8 solar radii.
Uses the corona and prominences of stars-look (branch cloud/stars-look-3), not a second version: python3 corona.py STARS_LOOK_DIR OUT.f32 [size]"""
import os, sys, numpy as np
sys.path.insert(0, os.path.abspath(sys.argv[1])); os.chdir(sys.argv[1])
import scenes as Z
n = int(sys.argv[3]) if len(sys.argv) > 3 else 1400; D = 40.; fov = 2 * np.degrees(np.arctan(8 / D))
L, c, o = Z.eclipse(1.0, dist=D, fov=fov, w=n, h=n); P = Z.proms(L.star, 14, 2); h = L.halpha(c, P)[..., 0] * 1.4e-5 * 9 / 5
x = (np.arange(n) + .5) / n * 16 - 8; r = np.hypot(*np.meshgrid(x, x)); m = o[..., 0]
for a in (1.1, 1.5, 2, 3, 5, 7): q = np.abs(r - a) < .04; print(f'r {a}: {np.median(m[q]):.2e} mean {m[q].mean():.2e}; Baumbach {1e-6 * (.0532 * a**-2.5 + 1.425 * a**-7 + 2.565 * a**-17):.2e}')
# the structure is the simulation's; the mean at each distance is the measured one (Baumbach's law, SECONDHAND), its dust part spread evenly
def level(m, r):
    B = lambda a: 1e-6 * (1.425 * a**-7 + 2.565 * a**-17); F = lambda a: 1e-6 * .0532 * a**-2.5; m = np.where(r > 1.004, m, 0); e = 1.004 + 10.4 * np.linspace(0, 1, 160)**2; k = np.array([m[(r >= a) & (r < b)].mean() for a, b in zip(e[:-1], e[1:])]); c = .5 * (e[1:] + e[:-1])
    k = np.exp(np.convolve(np.pad(np.log(np.maximum(k, 1e-13)), 1, 'edge'), [.25, .5, .25], 'valid')); q = np.maximum(r, 1.004); return m * np.interp(q, c, (B(c) + .35 * F(c)) / k) + .65 * F(q) * (r > 1.004)
m0 = m; m = level(m, r); print('brightest', m.max())
np.stack([m0, h], -1).astype('<f4').tofile(sys.argv[2] + '.raw'); np.concatenate([[n, 8], np.stack([m, h * (r > 1.004)], -1).ravel()]).astype('<f4').tofile(sys.argv[2])
