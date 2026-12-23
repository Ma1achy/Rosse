# How far a picture is from the many-ray truth: python3 -I compare.py truth.f32 other.f32 width. Linear light. Differences are taken after a 4-pixel blur, so that the grain of either is not counted.
import sys
import numpy as np
W = int(sys.argv[3]); a, b = (np.fromfile(p, np.float32).reshape(-1, W, 3) for p in sys.argv[1:3])
def blur(x, r=2):
    k = np.exp(-0.5 * (np.arange(-2 * r, 2 * r + 1) / r) ** 2); k /= k.sum()
    for ax in (0, 1): x = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2 * r, 'edge'), k, 'valid'), ax, x)
    return x
A, B = blur(np.minimum(a, 12)), blur(np.minimum(b, 12)); Y = np.array([.2126, .7152, .0722]); ya, yb = A @ Y, B @ Y; e = np.abs(yb - ya) / (ya + 0.02 * ya.mean())
print(f"mean colour truth {a.mean((0, 1)).round(4)} other {b.mean((0, 1)).round(4)}  ratio {(b.mean((0, 1)) / a.mean((0, 1))).round(3)}")
print(f"brightness difference: median {np.median(e):.3f}  90% {np.quantile(e, .9):.3f}  worst 1% {np.quantile(e, .99):.3f}")
