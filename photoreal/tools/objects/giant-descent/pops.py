"""Looks for jumps in the film: each frame against the mean of its two neighbours. A smooth move leaves little; a swap or a pop stands out. python3 pops.py FRAMEDIR"""
import sys, glob
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
import film as F
f = sorted(glob.glob(sys.argv[1] + '/p*.png')); X = np.stack(list(T(4).map(lambda p: np.asarray(Image.open(p).convert('RGB').resize((128, 72), Image.BOX), np.float32) / 255, f))); d = np.array([0] + [np.abs(X[i] - .5 * (X[i - 1] + X[i + 1])).mean() for i in range(1, len(X) - 1)] + [0]); m = X.mean((1, 2, 3)); lit = np.array([max(F.flashes((i + k) / F.FPS)[j] for k in (-1, 0, 1) for j in range(3)) > 0 for i in range(len(X))])
for i in range(3, len(X) - 3):
    near = np.median(d[max(i - 12, 1):i + 13])
    if d[i] > 2.5 * near + .0008 and not lit[i]: print(f'frame {i}, {i / F.FPS:.2f} s, {F.cam(i / F.FPS)[2]:.0f} km: {d[i]:.4f} against {near:.4f}')
for a in range(0, len(X), 48): s = slice(a, a + 48); q = ~lit[s]; print(f'{a / F.FPS:4.1f} s: change {100 * d[s][q].mean() if q.any() else 0:.2f} % largest {100 * d[s][q].max() if q.any() else 0:.2f} %, brightness {m[s].min():.2f}-{m[s].max():.2f}')
