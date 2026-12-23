"""Statistics of a cloud map beside a real one: brightness histogram, slope of the spectrum, drawn-out-ness (anisotropy) by scale.
python3 spectrum.py MAP ... ; MAP is a long-lat picture (north up) or a map.f32 of planet-clouds:WIDTH. The real map is not in the repository."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
Image.MAX_IMAGE_PIXELS = None
def load(a):
    if '.f32' in a:
        p, w = a.split(':'); m = np.fromfile(p, 'f4').reshape(-1, int(w), 16); t = sum(m[..., k + 2] * (m[..., k + 1] - m[..., k]) for k in (0, 3, 6, 12)); return (t / (t + 7.7)).astype(float)
    return np.asarray(Image.open(a).convert('L')).astype(float) / 255
for a in sys.argv[1:]:
    A = load(a); H, W = A.shape; km = 40030 / W; print(a, A.shape)
    for lo, hi in ((-15, 15), (15, 35), (-35, -15), (35, 60), (-60, -35)):
        s = A[int((90 - hi) / 180 * H):int((90 - lo) / 180 * H)]; q = np.percentile(s, [10, 25, 50, 75, 90, 98]).round(2); f = np.abs(np.fft.rfft(s - s.mean(1, keepdims=True), axis=1))**2; f = f.mean(0); k = np.arange(f.size) * 1.; L = 40030 * np.cos(np.radians((lo + hi) / 2)) / np.maximum(k, 1); c = (L > 40) & (L < 1000); slope = np.polyfit(np.log(1 / L[c]), np.log(f[c]), 1)[0]; an = []
        for sg in (1.2, 2.4, 5, 10):                                    # structure tensor: 0 round lumps, 1 parallel lines
            b = G(s, sg); gy, gx = np.gradient(b); gx = gx / np.cos(np.radians((lo + hi) / 2)); x, y, z = (G(q_, sg * 4) for q_ in (gx * gx, gy * gy, gx * gy)); e = np.sqrt((x - y)**2 + 4 * z * z); an.append(round(float((e).sum() / (x + y).sum()), 2))
        print(f'  lat {lo:4d}..{hi:3d} mean {s.mean():.2f} percentiles 10..98', q, f'slope {slope:.2f} drawn-out at', [round(2 * np.pi * g * km) for g in (1.2, 2.4, 5, 10)], 'km', an)
