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
B = lambda a: 1e-6 * (1.425 * a**-7 + 2.565 * a**-17); F = lambda a: 1e-6 * .0532 * a**-2.5; e = np.linspace(1.03, 11.4, 300); i = np.clip(np.digitize(r, e), 1, len(e) - 1); k = np.bincount(i.ravel(), m.ravel(), len(e)) / np.maximum(np.bincount(i.ravel(), None, len(e)), 1)
k = np.exp(np.convolve(np.pad(np.log(np.maximum(k, 1e-13)), 4, 'edge'), np.ones(9) / 9, 'valid')); q = np.maximum(r, 1.); m = m * np.interp(r, e, (B(e) + .35 * F(e)) / k) + .65 * F(q); m *= r > .99
np.concatenate([[n, 8], np.stack([m, h * (r > 1)], -1).ravel()]).astype('<f4').tofile(sys.argv[2])
