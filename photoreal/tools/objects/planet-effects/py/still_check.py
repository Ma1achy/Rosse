"""Does a clip hold still? python3 still_check.py FOLDER_OF_RAW [first last]. Reads linear light, matches each frame to the one before by whole-pixel shifts of 24-pixel blocks, and gives what is left: change of mean light, and of matched blocks' means."""
import sys, glob, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ground-close')); import develop as D
Y = np.array([.2126, .7152, .0722]); f = sorted(glob.glob(sys.argv[1] + '/*.raw')); L = lambda p: D.load(p)[0][..., :3] @ Y; a = L(f[0]); mean = [a.mean()]; left = []
for p in f[1:]:
    b = L(p); mean.append(b.mean()); h, w = a.shape; n = 24; r = 6; q = []
    for y in range(r, h - n - r, 60):
        for x in range(r, w - n - r, 60):
            A = a[y:y + n, x:x + n]; best = min(((np.abs(np.log(A + 1e-6) - np.log(b[y + v:y + v + n, x + u:x + u + n] + 1e-6)).mean(), v, u) for v in range(-r, r + 1, 1) for u in range(-r, r + 1, 1))); B = b[y + best[1]:y + best[1] + n, x + best[2]:x + best[2] + n]; q.append(abs(B.mean() / A.mean() - 1))
    left.append([np.median(q), np.quantile(q, .9)]); a = b
m = np.array(mean); l = np.array(left); print(f'{len(f)} frames; whole picture changes by {100 * np.abs(np.diff(m) / m[:-1]).max():.2f} % at most a frame; matched blocks: median {100 * np.median(l[:, 0]):.2f} %, worst frame {100 * l[:, 0].max():.2f} %, nine in ten under {100 * np.median(l[:, 1]):.2f} %')
