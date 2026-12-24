# Looks for pops and flicker in a clip: python3 -I flicker.py frame-000.png frame-001.png ... Each frame is cut in blocks; each block is found again in the frame before (it may have moved), and
# what is left is a change the camera's motion does not explain. 'grain' is the change pixel by pixel, 'level' the change of the block's mean brightness: a pop shows in level.
import sys
import numpy as np
from PIL import Image
B, SX, SY = 32, 28, 10
def load(p):
    a = np.asarray(Image.open(p).convert('RGB'), np.float32) @ np.array([.2126, .7152, .0722], np.float32); return a
f = [load(p) for p in sys.argv[1:]]; H, W = f[0].shape; ys, xs = np.arange(SY, H - B - SY, B), np.arange(SX, W - B - SX, B); L = np.zeros((len(f) - 1, len(ys), len(xs))); G = L.copy(); S = L.copy()
def sums(a): return a[:, :B * len(xs)].reshape(len(ys), B, len(xs), B)
for t in range(1, len(f)):
    here = f[t][SY:SY + B * len(ys), SX:SX + B * len(xs)]; best = np.full((len(ys), len(xs)), 1e9)
    for dy in range(-SY, SY + 1):
        for dx in range(-SX, SX + 1):
            d = sums(here - f[t - 1][SY + dy:SY + dy + B * len(ys), SX + dx:SX + dx + B * len(xs)]); e = np.abs(d[:, ::2, :, ::2]).mean((1, 3)); m = e < best
            if m.any(): best[m] = e[m]; L[t - 1][m] = d.mean((1, 3))[m]
    G[t - 1] = best
A = np.abs(L)
print(f"frames {len(f)}, blocks {A.size}. After following the motion, /255: grain median {np.median(G):.2f}; level median {np.median(A):.2f}, 99% {np.quantile(A, .99):.2f}, worst {A.max():.2f}")
whole = np.abs(L.mean((1, 2))); print(f"whole picture from one frame to the next: worst {whole.max():.2f} at frame {whole.argmax() + 1}")
for k in np.argsort(-A, axis=None)[:4]:
    t, y, x = np.unravel_index(k, A.shape); print(f"  frame {t + 1}, pixel {SX + x * B},{SY + y * B}: level {L[t, y, x]:+.2f}, grain {G[t, y, x]:.1f}")
