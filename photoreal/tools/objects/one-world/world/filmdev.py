"""Develops the frames of a flight. Exposure follows the light at the camera (its key), smoothed over a third of a second as an iris would. filmdev.py FOLDER PART PARTS"""
import glob, os, sys, numpy as np, develop as V
d, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sorted(glob.glob(d + '/*.lin')); K = np.log([V.key_of(f) for f in fs]); fov = [float(open(f + '.key').read().split()[1]) for f in fs]; w = np.exp(-.5 * (np.arange(-12, 13) / 4.)**2); w /= w.sum(); Ks = np.convolve(np.pad(K, 12, 'edge'), w, 'valid')
for i, f in enumerate(fs):
    if i % parts != part: continue
    o = f[:-4] + '.png'
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): continue
    V.D.save(V.picture(f, fov=fov[i], key=float(np.exp(Ks[i]))), o)
