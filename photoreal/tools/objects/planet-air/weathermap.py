"""Bakes ../planet-atmospheres' weather and land into one longitude-latitude map: water-cloud depth, ice-cloud depth, height of land.
python3 weathermap.py DAY OUT.map [width]. A stand-in: `planet-clouds` and `planet-land` own the real maps."""
import sys, air, numpy as np
import earthlike as E
from weather import lonlat_grid, DAY
if __name__ == '__main__':
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 4096; P, _, _ = lonlat_grid(w, w // 2); C, _ = E.weather(P, float(sys.argv[1]) * DAY, 11, 40000. / w, trace_grid=1024); h = E.surface(P, 11, 40000. / w)
    M = np.stack([C[:, 0], C[:, 2], h], -1).astype('<f4').reshape(w // 2, w, 3)
    with open(sys.argv[2], 'wb') as f: np.array([w, w // 2], '<u4').tofile(f); M.tofile(f)
    print('mean depth', M[..., 0].mean(), M[..., 1].mean(), 'cover', (M[..., 0] > .5).mean(), 'land', (h > 0).mean())
    from PIL import Image
    a = 1 - np.exp(-.2 * M[..., 0]); g = np.where((h > 0).reshape(a.shape), .35, .12); Image.fromarray(((a + (1 - a) * g) * 255).astype('u1')).resize((1200, 600)).save(sys.argv[2] + '.png')
