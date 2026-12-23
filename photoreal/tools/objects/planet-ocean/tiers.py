"""python3 tiers.py ref.png default.png cheap.png out.png   settings side by side; under them the difference from the reference after a 16 px blur, times 30. The cheap one has other waves from the same spectrum, so there only the statistics compare."""
import sys, numpy as np
from PIL import Image
a = [np.asarray(Image.open(p).convert('RGB'), float) for p in sys.argv[1:4]]; h, w = a[0].shape[:2]; c = slice(h // 5, h // 5 + h // 2); x = slice(w // 4, w // 4 + w // 2)
low = lambda i: np.asarray(Image.fromarray(np.clip(i, 0, 255).astype('u1')).resize((w // 16, h // 16), Image.BOX).resize((w, h), Image.BILINEAR), float)
row = lambda q: np.concatenate(q, 1); d = [np.clip(128 + 30 * (low(i) - low(a[0])), 0, 255) for i in a]
Image.fromarray(np.concatenate([row([i[c, x] for i in a]), row([i[c, x] for i in d])], 0).astype('u1')).save(sys.argv[4])
for n, i in zip(('reference', 'default', 'cheap'), a): print(n, 'mean', i.mean().round(2), 'mean change after 16 px blur', np.abs(low(i) - low(a[0])).mean().round(2), 'contrast', i[h // 2:].std().round(2))
