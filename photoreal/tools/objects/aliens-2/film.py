"""Develops the raw frames of one clip with one exposure, taken from its middle frame, and joins them. python3 film.py NAME [zone]"""
import glob, os, sys, subprocess, numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here + '/../cinematic-light'); import develop as D
ZONE = dict(threestep=.25, weir=.3, lampfisher=.1, twain=.3, moorling=.2, glazier=.2)
n = sys.argv[1]; d = f'{here}/out/clip-{n}'; fs = sorted(glob.glob(d + '/*.raw'), key=lambda f: int(os.path.basename(f)[:-4])); zone = float(sys.argv[2]) if len(sys.argv) > 2 else ZONE.get(n, 0)
a, m = D.load(fs[len(fs) // 2]); gain = D.exposure(np.maximum(a, 0), D.Film(zone=zone)); w = 0
for i, f in enumerate(fs):
    a, m = D.load(f); Image.fromarray(D.develop(a, D.Film(gain=gain, white=m['white'], seed=i + 1, grain=.004))).save(f'{d}/{i:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', d + '/%04d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', f'{here}/out/{n}.mp4'], check=True); print(n, len(fs), 'frames')
