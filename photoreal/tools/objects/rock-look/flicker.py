# Looks for pops in a clip: python3 -I flicker.py frame-000.png frame-001.png ... Each frame is cut in 16 x 9 blocks. A pop is a block whose brightness leaves the line between
# the frame before and the frame after by more than its neighbours in time do. Prints the overall unsteadiness and the worst places.
import sys
import numpy as np
from PIL import Image
f = []
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGB'), np.float32) @ np.array([.2126, .7152, .0722], np.float32); H, W = a.shape; h, w = H // 9, W // 16
    f.append(a[:h * 9, :w * 16].reshape(9, h, 16, w).mean((1, 3)))
f = np.stack(f); d = np.abs(f[1:-1] - 0.5 * (f[:-2] + f[2:])); typical = np.median(d, 0) + 0.25
print(f"frames {len(f)}  mean brightness {f.mean():.1f}/255, first {f[0].mean():.1f}, last {f[-1].mean():.1f}")
print(f"off the line between its neighbours, /255: median {np.median(d):.2f}  99% {np.quantile(d, .99):.2f}  worst {d.max():.2f}")
s = d / typical; o = np.argsort(-d, axis=None)[:5]
for k in o:
    t, y, x = np.unravel_index(k, d.shape); print(f"  frame {t + 1} block x {x} y {y}: {d[t, y, x]:.2f} ({s[t, y, x]:.1f} times usual there)")
