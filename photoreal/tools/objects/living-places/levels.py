"""Compares pictures of one wood at two levels: python3 levels.py DIR place ... Means in red, green, blue, the spread of brightness at pixel and at 8 pixel size, and rows from far to near."""
import sys, numpy as np
def load(p): b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., :3]
def lum(a): return a @ np.array([.2126, .7152, .0722])
def box(l, k): h, w = l.shape; return l[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))
d = sys.argv[1]
for n in sys.argv[2:]:
    a = load(f'{d}/{n}-single.raw')
    for t in ('cells', 'squares'):
        b = load(f'{d}/{n}-{t}.raw'); A, B = lum(a), lum(b); rows = [(B[i::1][:40].mean() / A[i::1][:40].mean()) for i in range(0, A.shape[0] - 39, 60)]
        print(f"{n:12} {t:8} over single: red {b[...,0].mean()/a[...,0].mean():.3f} green {b[...,1].mean()/a[...,1].mean():.3f} blue {b[...,2].mean()/a[...,2].mean():.3f}; contrast at 1 px {np.std(B)/B.mean():.2f} against {np.std(A)/A.mean():.2f}, at 8 px {np.std(box(B,8))/B.mean():.3f} against {np.std(box(A,8))/A.mean():.3f}; bands of rows " + ' '.join(f'{r:.2f}' for r in rows))
