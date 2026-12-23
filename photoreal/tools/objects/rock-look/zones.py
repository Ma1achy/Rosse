# Mean light in blocks, truth over other: python3 -I zones.py truth.f32 other.f32 width
import sys
import numpy as np
W = int(sys.argv[3]); a, b = (np.fromfile(p, np.float32).reshape(-1, W, 3) for p in sys.argv[1:3]); n = W // 8
for j in range(0, a.shape[0] - n // 2, n): print(" ".join(f"{b[j:j+n, i:i+n].mean() / max(a[j:j+n, i:i+n].mean(), 1e-9):5.2f}" for i in range(0, W - n // 2, n)))
