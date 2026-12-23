"""Look at a flat map of columns: layers, whole albedo, and cover by latitude. python3 mapview.py map.f32 WIDTH out.png"""
import sys, numpy as np
from PIL import Image
m = np.fromfile(sys.argv[1], 'f4').reshape(-1, int(sys.argv[2]), 24); t = [m[..., 3 * k + 2] * (m[..., 3 * k + 1] - m[..., 3 * k]) for k in (0, 1, 2, 4)]; A = lambda t: t / (t + 7.7); al = lambda t: (np.clip(A(t), 0, 1)**.45 * 255).astype('u1'); T = sum(t)
Image.fromarray(np.concatenate([np.concatenate([al(t[0]), al(t[1])], 1), np.concatenate([al(t[2]), al(t[3])], 1)], 0)).save(sys.argv[3])
H = T.shape[0]; lat = 90 - (np.arange(H) + .5) * 180 / H; w = np.cos(np.radians(lat)); E = [[0, .50], [5, .62], [9, .55], [15, .42], [22, .42], [30, .48], [38, .60], [47, .72], [58, .80], [68, .74], [80, .65], [90, .6]]
if len(sys.argv) > 4:
    c = (T > .4).mean(1); print('cover', (c * w).sum() / w.sum(), 'mean albedo of cloud', ((A(T)).mean(1) * w).sum() / w.sum(), 'median tau', np.median(T[T > .4]));
    print('low, deep, ice cover', [round(float(((x > .4).mean(1) * w).sum() / w.sum()), 2) for x in t])
    for a in range(-80, 81, 10): k = np.abs(lat - a) < 5; print(a, 'cover %.2f (Earth about %.2f)' % (c[k].mean(), np.interp(abs(a), *np.array(E).T)), 'layers', *['%.2f' % (x[k] > .4).mean() for x in t], 'albedo %.2f' % A(T[k]).mean())
