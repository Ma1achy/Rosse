#!/usr/bin/env python3
"""Develops the walk with one exposure for all frames, checks it for jumps, and joins it. film.py DIR out.mp4"""
import glob
import os
import subprocess
import sys
import numpy as np
from PIL import Image
from camera import load, develop, srgb, LUM

d, out = sys.argv[1:3]; f = sorted(glob.glob(d + '/*.f32')); x = load(f[len(f) // 2]); develop(x, light=load.light); g = develop.gain; means, steps, last = [], [], None
for i, p in enumerate(f):
    x = load(p); y = develop(x, light=load.light, gain=g, seed=i); Image.fromarray((np.clip(srgb(y), 0, 1) * 255 + .5).astype(np.uint8)).save(p[:-4] + '.png'); l = x @ LUM; means.append(l.mean())
    s = l[:l.shape[0] // 8 * 8, :l.shape[1] // 8 * 8].reshape(l.shape[0] // 8, 8, -1, 8).mean((1, 3)); steps.append(0 if last is None else np.abs(s - last).mean() / s.mean()); last = s
s = np.array(steps[1:]); m = np.array(means); print(f'{len(f)} frames; mean light changes by at most {np.abs(np.diff(m) / m[1:]).max():.2%} a frame; change of 8-pixel blocks: middle {np.median(s):.3f}, greatest {s.max():.3f} at frame {int(s.argmax()) + 1}')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', d + '/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
