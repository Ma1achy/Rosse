import sys, os, numpy as np; from PIL import Image; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import look
out, n, *fs = sys.argv[1:]; n = int(n); R = []
for f in fs:
    a = look.load(f); a = look.film(a) if 'light' in f else np.clip(.45 + (a - np.median(a)) * min(.17 / max((np.percentile(a, 84) - np.percentile(a, 16)) / 2, 1e-3), 6), 0, 1); R.append(np.asarray(Image.fromarray((a * 255).astype('uint8')).resize((480, 360))))
while len(R) % n: R.append(R[0] * 0)
Image.fromarray(np.vstack([np.hstack(R[i:i + n]) for i in range(0, len(R), n)])).save(out)
