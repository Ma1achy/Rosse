"""Develops every picture of a clip with one exposure, that of its middle picture. python3 develop.py DIR [stops=0]"""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../cinematic-light')
import develop as D
from PIL import Image
d = sys.argv[1]; st = {'fanhand': -1.3, 'scroll': .3, 'shadeglider': .3}.get(d.rsplit('-', 1)[-1], .1); R = sorted(glob.glob(d + '/*.raw')); L = (31.01, 18.05, 6.92); k = dict(warm=.45, light=L, white='living')
a, m = D.load(R[len(R) // 2]); D.develop(a, D.Film(**k, stops=st)); g = D.develop.gain
for i, r in enumerate(R): a, m = D.load(r); Image.fromarray(D.develop(a, D.Film(**k, gain=g, seed=i))).save(f'{d}/f{i:04d}.png'); os.remove(r)
