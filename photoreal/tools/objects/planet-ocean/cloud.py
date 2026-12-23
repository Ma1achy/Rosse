"""python3 cloud.py SEA.lin WITH.lin WITHOUT.lin OUT.lin: lays planet-clouds' cloud over a sea drawn from orbit.
The sea shows through as far as the cloud lets it: sum = with + (sea - without) * clearness of cloud alone."""
import sys, numpy as np
s, a, b, o = sys.argv[1:5]; S = open(s, 'rb').read(); w, h = np.frombuffer(S[:8], '<u4')
def lin(p): d = open(p, 'rb').read(); assert tuple(np.frombuffer(d[:8], '<u4')) == (w, h), 'sizes differ'; return np.frombuffer(d[8:], '<f4').reshape(h, w, 4)
A, B, sea = lin(a), lin(b), np.frombuffer(S[24:], '<f4').reshape(h, w, 3); k = 1 / 133100.; t = np.clip(A[..., 3:] / np.maximum(B[..., 3:], 1e-4), 0, 1)
open(o, 'wb').write(S[:24] + np.maximum(A[..., :3] * k + (sea - B[..., :3] * k) * t, 0).astype('<f4').tobytes())
