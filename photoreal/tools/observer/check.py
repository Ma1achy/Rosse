"""Films frame by frame: popping, seams and grain. python3 -I check.py <dir> <prefix> [bent]

For each pair of neighbours: the mean brightness step, the largest patch step (32 px blocks) against the steps on either side
(a pop is a step the frames before and after do not share), and the grain: the part of each frame a 3 x 3 median removes, away
from stars. Seams: the strongest straight row or column of steps in any frame, against the ordinary row."""
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter
d, prefix = sys.argv[1], sys.argv[2]
names = sorted(glob.glob(os.path.join(d, prefix + '[0-9]*.png')))
def load(n):
    im = Image.open(n).convert('RGB'); a = np.asarray(im, float); m = np.asarray(im.filter(ImageFilter.MedianFilter(3)), float)
    return a.mean(-1), m.mean(-1)
F = [load(n) for n in names]; h, w = F[0][0].shape
def blocks(x): b = 32; y = x[:h // b * b, :w // b * b]; return y.reshape(h // b, b, w // b, b).mean((1, 3))
B = np.array([blocks(m) for _, m in F]); step = np.diff(B, axis=0); mean = B.mean((1, 2))
print(f'{len(F)} frames, {w} x {h}')
print('mean level        ', ' '.join(f'{v:.0f}' for v in mean[:: max(1, len(F) // 16)]))
print('largest mean step ', f'{np.abs(np.diff(mean)).max():.2f} levels')
if len(F) > 3:
    jerk = np.abs(step[1:-1] - .5 * (step[:-2] + step[2:])).max((1, 2)); k = int(jerk.argmax()) + 1
    print('largest pop       ', f'{jerk.max():.2f} levels in a block, frame {k} to {k + 1} (median {np.median(jerk):.2f})')
g = [np.abs(a - m)[np.abs(a - m) < 12].std() for a, m in F]; print('grain             ', f'{np.mean(g):.2f} levels, frame to frame spread {np.std(g):.2f}')
seam = []
for _, m in F:
    for ax in (0, 1):
        s = np.diff(m, axis=ax); line = np.abs(s.mean(1 - ax)); seam.append(line.max() / (np.median(line) + .05))
print('strongest seam    ', f'{max(seam):.1f} x the ordinary row')
