"""Error against cost: errcost.py REF.lin OUT.lin ... : root mean square difference of exposed brightness in blocks of 4 x 4 pixels, % of white, and bias."""
import sys, numpy as np
def L(p): b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[8:], '<f4').reshape(h, w, 4)[..., :3] @ [.2126, .7152, .0722]; a = 1 - np.exp(-(np.maximum(a, 0) * 1.3 / 28000 * 1.2)**1.38); h, w = h // 4 * 4, w // 4 * 4; return a[:h, :w].reshape(h // 4, 4, w // 4, 4).mean((1, 3))
r = L(sys.argv[1])
for p in sys.argv[2:]: d = L(p) - r; print(p.split('/')[-1], 'rms %.2f %%  bias %+.2f %%' % (100 * np.sqrt((d**2).mean()), 100 * d.mean()))
