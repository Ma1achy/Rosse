#!/usr/bin/env python3
"""Sun against shade in our own linear pictures: light on the same rock in sun and in shadow, and the colour of the shadow. light.py file.f32 x0,y0,x1,y1(sun) x0,y0,x1,y1(shade)"""
import sys
import numpy as np
from camera import load, LUM
x = load(sys.argv[1]); h, w = x.shape[:2]
def mean(b): a = [float(v) for v in b.split(',')]; return x[int(a[1] * h):int(a[3] * h), int(a[0] * w):int(a[2] * w)].reshape(-1, 3).mean(0)
s, d = mean(sys.argv[2]), mean(sys.argv[3]); r = d / (d @ LUM) / (s / (s @ LUM))
print(f'sun over shade {s @ LUM / (d @ LUM):.1f}; shade colour against sun r {r[0]:.2f} g {r[1]:.2f} b {r[2]:.2f}')
