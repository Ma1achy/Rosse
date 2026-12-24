"""Step 1 for the ringed planet: OLD (../ringed-giants develop.py, stars exposed 40 times longer) beside the shared step, from one linear picture. pair_ring.py DIR OUT.png [name]"""
import sys, numpy as np
import space as X, pairs as P
from PIL import Image
d, o = sys.argv[1:3]; n = sys.argv[3] if len(sys.argv) > 3 else 'saturn-crescent'; L = X.screen(np.load(f'{d}/{n}.npy')); old = np.asarray(Image.open(f'{d}/{n}.png').convert('RGB')); y = L @ X.new.LUM; lit = y > .5 * np.percentile(y, 99.5); g = .18 / float(np.exp(np.log(y[lit]).mean())) * 2 ** .9; new = X.new.develop(L, X.new.Film(white='space', gain=g), spots=False); P.side(old, new, o, 'OLD', 'NEW: same light, the shared developing step, honest stars'); print('OLD', X.new.spread(old), 'NEW', X.new.spread(new))
h, w = y.shape; f = lambda b: float(np.exp(np.log(np.maximum(y[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)], 1e-9)).mean())); print('lit globe over globe in ring shadow (light):', round(f((.60, .33, .63, .40)) / f((.36, .28, .42, .32)), 1))
