"""Looks for jumps in a clip: python3 jumps.py 'OUT/flyin-*.png'. A jump is a step in mean brightness or green, or in frame-to-frame change, that stands out from its neighbours."""
import glob, sys
import numpy as np
from PIL import Image
f = [(np.asarray(Image.open(p).convert('RGB').resize((200, 112), Image.BOX)) / 255.) ** 2.2 for p in sorted(glob.glob(sys.argv[1]))]
m = np.array([a.mean((0, 1)) for a in f]); step = np.diff(m[:, 1]) / m[:-1, 1]; ch = np.array([np.abs(b - a).mean() / a.mean() for a, b in zip(f, f[1:])])
near = lambda v: np.array([np.median(np.delete(v[max(0, i - 3):i + 4], min(i, 3))) for i in range(len(v))])
odd, out = ch / near(ch), step - near(step)
print(len(f), 'frames; largest step in mean green beyond its neighbours %.1f %% at frame %d; change between frames at most %.2f times its neighbours, at frame %d' % (100 * np.abs(out).max(), np.abs(out).argmax() + 1, odd.max(), odd.argmax() + 1))
print('worst five:', ' '.join(f'{i + 1}:{odd[i]:.2f}/{100 * out[i]:+.1f}%' for i in np.argsort(-odd)[:5]))
