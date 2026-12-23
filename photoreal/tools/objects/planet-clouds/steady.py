"""Does the descent pop or swim? Frames taken straight down at falling heights: each is cut to the ground the next one shows and compared with it.
python3 steady.py FOV h0 h1 frame0.lin frame1.lin ...   (heights fall evenly in their logarithm from h0 to h1)
Brightness: mean light of the shared ground, next over this. Match: correlation after blurring both to the coarser pixel. Shift: best offset in pixels."""
import sys, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter as G
from develop import load
fov, h0, h1 = map(float, sys.argv[1:4]); F = sys.argv[4:]; n = len(F); H = [h0 * (h1 / h0)**(i / (n - 1)) for i in range(n)]; R = 6371.; k0 = np.tan(np.radians(fov / 2)); worst = [1, 1]
def ground(k, h): # central angle seen at tangent k from height h
    a = np.arctan(k); return np.arcsin(np.clip((R + h) / R * np.sin(a), -1, 1)) - a
L = [load(f)[..., 1] for f in F]; w = L[0].shape[1]
for i in range(n - 1):
    a, b = L[i], L[i + 1]; hh, ww = a.shape; y, x = np.indices(a.shape); u = (x + .5 - ww / 2) / (ww / 2) * k0; v = (y + .5 - hh / 2) / (ww / 2) * k0; k = np.hypot(u, v); t = ground(k, H[i]); d = np.sin(t) * R / (H[i + 1] + R * (1 - np.cos(t))); s = d / np.maximum(k, 1e-9); q = H[i] / H[i + 1]
    m = (np.abs(u * s) < k0 * .97) & (np.abs(v * s) < k0 * .97 * hh / ww); bb = G(b, .5 * q); B = map_coordinates(bb, [v * s / k0 * ww / 2 + hh / 2 - .5, u * s / k0 * ww / 2 + ww / 2 - .5], order=1); A = G(a, .5); ys, xs = np.nonzero(m); sl = (slice(ys.min() + 3, ys.max() - 2), slice(xs.min() + 3, xs.max() - 2)); best = max((np.corrcoef(np.roll(A, (dy, dx), (0, 1))[sl].ravel(), B[sl].ravel())[0, 1], dx, dy) for dx in range(-2, 3) for dy in range(-2, 3)); r = B[sl].mean() / A[sl].mean()
    print(f'{H[i]:8.1f} -> {H[i+1]:7.1f} km  brightness {r:.3f}  match {best[0]:.3f}  shift {best[1:]}')
