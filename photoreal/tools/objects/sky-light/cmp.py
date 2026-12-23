"""Error of each picture against the truth. python3 cmp.py TRUTH.lin IN.lin..."""
import sys, numpy as np, camera as P
T, S = P.load(sys.argv[1]); C = 6 if T.shape[0] % 6 == 0 else 5
def box(a, k): h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3))
for p in sys.argv[2:]:
    A = P.load(p)[0]; a, t = box(A, 5), box(T, 5); r = a / t; print(p, 'ratio by band', np.round(a.mean((0, 1)) / t.mean((0, 1)), 3), 'rms %', np.round(100 * np.sqrt(((r - 1)**2).mean((0, 1))), 1))
