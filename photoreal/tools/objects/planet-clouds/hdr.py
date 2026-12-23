"""Linear pictures as Radiance RGBE, gzipped: python3 hdr.py IN.lin OUT.hdr.gz. Units cd/m2; one byte of shared exponent, about 1 % steps."""
import sys, gzip, numpy as np
from develop import load
L = np.maximum(load(sys.argv[1])[..., :3], 0); m = L.max(-1); f, e = np.frexp(m); k = np.where(m > 1e-32, f * 256 / np.maximum(m, 1e-32), 0); o = np.concatenate([(L * k[..., None]).clip(0, 255).astype('u1'), np.where(m > 1e-32, e + 128, 0).clip(0, 255).astype('u1')[..., None]], -1)
with gzip.open(sys.argv[2], 'wb', 6) as g: g.write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % L.shape[:2]); g.write(o.tobytes())
