"""Numbers set beside published ones: height and flare of the scattering surface, lane thickness by wavelength, sand thickness."""
import numpy as np
from light import *
import scenes


def surface(s, um=1.65):
    o = optics(um); k = o[:, :2].sum(1); t = k[0] * s.G[..., 2] + k[1] * s.G[..., 3]; lat = np.array([lat_of(j, s.G.shape[1]) for j in range(s.G.shape[1])]); r = s.r0 * np.exp(s.dl * (np.arange(s.G.shape[0]) + .5)); R, Z = [], []
    up = lat > 0
    for i in range(len(r)):
        if not 15 < r[i] < 130: continue
        q = t[i, up].mean(1); j = np.nonzero(q > 1)[0]
        if len(j): a = lat[up][j[-1]]; R.append(r[i] * math.cos(a)); Z.append(r[i] * math.sin(a))
    R, Z = np.array(R), np.array(Z); b, a = np.polyfit(np.log(R), np.log(Z), 1); return math.exp(a + b * math.log(100)), b


def lane(name, half=30):
    """Distance in pixels between the bright edges above and below the lane, mean of the central columns, per band."""
    z = np.load(f'out/linear/{name}.npz'); a = z['img']; h, w = a.shape[:2]; out = []
    from scipy.ndimage import gaussian_filter1d
    for b in range(3):
        for off in (60,):
            p = a[:, w // 2 + off:w // 2 + off + half, b]; p = gaussian_filter1d(np.median(p, 1), 2); m = h // 2; out.append((np.argmax(p[m:]) + m) - np.argmax(p[:m]))
    return out


if __name__ == '__main__':
    s = scenes.main(shape=(600, 192, 96), octaves=3, verbose=False); z, b = surface(s); print(f'surface at 100 au, 1.65 um: {z:.1f} au, flare {b:.2f}  (measured by others: 16.2 au, 1.22)')
    for n in ('visible-87.5', 'nir-87.5', 'mir-87.5'):
        if os.path.exists(f'out/linear/{n}.npz'): print(n, 'lane, au, long to short band:', [round(x * 480 / 1600, 1) for x in lane(n)])
