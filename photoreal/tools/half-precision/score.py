"""score.py <replay out dir> <tag> [reference name, default f32]: replay.ts output, every build against the reference.
Levels are 8-bit display values through an asinh survey stretch with white at the 99th percentile (sRGB), no smoothing."""
import glob, os, sys
import numpy as np

d, tag, ref = sys.argv[1], sys.argv[2], (sys.argv[3:] or ['f32'])[0]
W, H = map(int, open(f'{d}/{tag}.size').read().split())
load = lambda n: np.fromfile(f'{d}/{tag}.{n}.f32', 'f4').reshape(H, W, 4).astype('f8')

def levels(c, white):
    x = np.clip(np.arcsinh(9.2 * c / white) / np.arcsinh(9.2), 0, 1)
    return 255 * np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-12) ** (1 / 2.4) - .055)

def smooth(a, n=8):
    """Means of n x n blocks: grain averages away, bands and offsets stay."""
    h, w = a.shape[0] // n * n, a.shape[1] // n * n
    return a[:h, :w].reshape(h // n, n, w // n, n, -1).mean((1, 3))

R = load(ref)
white = np.quantile(R[..., 1:], .99)
L, tau = levels(R[..., 1:], white), R[..., 0]
print(f'{tag}: {W * H} rays, tau median {np.median(tau):.3g} max {tau.max():.3g}, light max/median {R[..., 1:].max() / np.median(R[..., 1:]):.3g}, max/min {R[..., 1:].max() / R[..., 1:].min():.2e}')
for f in sorted(glob.glob(f'{d}/{tag}.*.f32')):
    name = os.path.basename(f)[len(tag) + 1:-4]
    if name == ref: continue
    A = load(name)
    if not np.isfinite(A).all(): print(f'  {name}: NOT FINITE in {(~np.isfinite(A)).any(-1).sum()} rays'); continue
    dt, e = A[..., 0] - tau, levels(A[..., 1:], white) - L
    m = np.abs(e).max(-1)
    rel = np.abs(A[..., 1:] / np.maximum(R[..., 1:], 1e-30) - 1)[R[..., 1:] > 0]  # the same at any exposure
    q = np.quantile(tau, np.linspace(0, 1, 11))
    by_tau = [e[(tau >= a) & (tau <= b)].mean() for a, b in zip(q, q[1:])]
    print(f'  {name:8s} dtau mean {dt.mean():+.1e} rms {dt.std():.1e} max {abs(dt).max():.1e}, column {100 * (A[..., 0].sum() / tau.sum() - 1):+.4f}% | '
          f'levels mean {e.mean():+.4f} p99 {np.quantile(m, .99):.3f} max {m.max():.2f}, over 1: {100 * (m > 1).mean():.3f}%, 8-bit value changed {100 * (np.round(L + e) != np.round(L)).any(-1).mean():.2f}% | '
          f'light relative p99 {np.quantile(rel, .99):.1e} max {rel.max():.1e}, total {100 * (A[..., 1:].sum() / R[..., 1:].sum() - 1):+.4f}% | 8x8 means max {np.abs(smooth(e)).max():.3f}, by tau decile {min(by_tau):+.3f}..{max(by_tau):+.3f}')
