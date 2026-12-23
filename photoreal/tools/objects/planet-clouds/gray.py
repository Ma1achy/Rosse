"""A map.f32 as one brightness picture (cloud albedo), like the usual satellite cloud maps. python3 gray.py map.f32 WIDTH out.png [layers]"""
import sys, numpy as np
from PIL import Image
m = np.fromfile(sys.argv[1], 'f4').reshape(-1, int(sys.argv[2]), 24); t = [m[..., k + 2] * (m[..., k + 1] - m[..., k]) for k in (0, 3, 12, 6)]; A = lambda t: t / (t + 7.7)
Image.fromarray((np.clip(A(sum(t)), 0, 1) * 255).astype('u1')).save(sys.argv[3])
if len(sys.argv) > 4: a = [(np.clip(A(x), 0, 1)**.6 * 255).astype('u1') for x in t]; Image.fromarray(np.concatenate([np.concatenate(a[:2], 1), np.concatenate(a[2:], 1)], 0)).save(sys.argv[4])
