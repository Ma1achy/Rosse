"""python3 flicker.py FRAME.png ...: does a clip flicker or pop? Mean brightness from frame to frame; and the share of 8 x 8 blocks that flash,
that is, differ from the mean of the frames before and after by more than 6 % of white. Steady motion gives few."""
import sys, numpy as np
from PIL import Image
def load(p): a = np.asarray(Image.open(p).convert('L'), float) / 255; h, w = a.shape[0] // 8 * 8, a.shape[1] // 8 * 8; return a[:h, :w].reshape(h // 8, 8, w // 8, 8).mean((1, 3))
A = np.stack([load(p) for p in sys.argv[1:]]); m = A.mean((1, 2)); d = np.abs(np.diff(m)); f = np.abs(A[1:-1] - .5 * (A[:-2] + A[2:])); s = (f > .06).mean((1, 2)); step = np.abs(np.diff(A, axis=0)).mean((1, 2))
print(f'{len(A)} frames. Mean brightness {m.min():.3f}-{m.max():.3f}, largest step {d.max():.4f}. Change a frame {step.mean():.4f}, largest {step.max():.4f} at frame {step.argmax() + 1}. Blocks that flash: mean {100 * s.mean():.2f} %, worst {100 * s.max():.2f} % at frame {s.argmax() + 1}')
