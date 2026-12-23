"""measure.py light GAL DIR: (b) and (c) in light. The nebula's line light, no dust, summed over the picture times distance squared, at each distance:
it must be the same from a map of its front (near) and from the round glow drawn far off, and equal the light its photons give."""
import glob, json, sys
import numpy as np
def light(gal, d, target=204):
    S = dict(l.split(None, 1) for l in open(gal + '/scene.txt')); pc = float(S['pc']); T = np.fromfile(gal + '/tables.f32', 'f4').reshape(-1, 4); row = int(S['hiiRow']) + 6 * target
    st = [f for n in (512, 256, 128, 64) for f in glob.glob(f'{gal}/map_{target}_{n}.bin')]; out = {}
    for f in sorted(glob.glob(d + '/l[0-9]*.sky.f32'), key=lambda f: int(f.split('/l')[-1].split('.')[0])):
        D = int(f.split('/l')[-1].split('.')[0]); q = {l.split()[0]: [float(x) for x in l.split()[1:]] for l in open(f.replace('.sky.f32', '.txt')) if not l.startswith('map')}; n = int(q['size'][0]); k = 2 * np.tan(q['fov'][0] / 2) / n
        a = np.fromfile(f, 'f4').reshape(n, n, 4)[..., 3].astype('f8'); y, x = np.mgrid[:n, :n]; ct = 1 / np.sqrt(1 + ((x + .5 - n / 2) * k) ** 2 + ((y + .5 - n / 2) * k) ** 2)
        edge = np.median(np.concatenate([a[:6].ravel(), a[-6:].ravel(), a[:, :6].ravel(), a[:, -6:].ravel()])); mapped = any(l.startswith(f'map {target} ') for l in open(f.replace('.sky.f32', '.txt')))
        out[D] = (((a - edge) * k * k * ct ** 3).sum() * (D / pc) ** 2, mapped)
    red = T[8, 0] + T[9, 0] + T[10, 0]
    for f in st:
        s = np.fromfile(f, 'f4', 4); print(f.split('/')[-1], 'photons used x line light', '%.4g' % (T[row + 3, 2] * s[1] * s[2] * red))
    for D, (L, m) in out.items(): print('%5d pc  %-7s %.4g' % (D, 'map' if m else 'glow', L))
if __name__ == '__main__': light(sys.argv[2], sys.argv[3])
