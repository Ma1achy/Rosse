"""A clip from its frames: one meter for all, eased from frame to frame as an eye would, then a film file.
python3 clip.py DIR OUT.mp4 [fps=24] [own=1: each picture metered by itself] [blend=2: frames shown for each one drawn, blended] [fov=62] [bias=0] [name=value for camera.py]"""
import sys, glob, os, subprocess, numpy as np
import picture as V, camera as C
d, out = sys.argv[1:3]; blend = 2; k = dict(x.split('=') for x in sys.argv[3:]); fps = k.pop('fps', '24'); blend = int(k.pop('blend', '2')); star = k.pop('star', 'earth'); k = {a: float(b) for a, b in k.items()}; k.setdefault('fov', 62.); bias = k.pop('bias', 0.); own = k.pop('own', 0.)
f = sorted(glob.glob(d + '/*.lin')); m = np.log([V.meter(C.load(x)[0], star) for x in f]); raw = m; w = np.exp(-.5 * (np.arange(-24, 25) / 2.5) ** 2); w /= w.sum(); m = np.minimum(np.convolve(np.pad(m, 24, 'edge'), w, 'valid'), raw + .25) if not own else raw
from multiprocessing import Pool
def one(i): I, _ = V.picture(f[i], expo=float(np.exp(m[i]) * 2 ** bias), star=star, **k); C.D.save(I, f[i][:-4] + '.png')
if __name__ == '__main__':
    with Pool(4) as p: p.map(one, range(len(f)))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(float(fps) / blend), '-pattern_type', 'glob', '-i', d + '/*.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-vf', (f'minterpolate=fps={fps}:mi_mode={'blend' if blend < 5 else 'dup'},' if blend > 1 else '') + 'pad=ceil(iw/2)*2:ceil(ih/2)*2', out], check=True); print(out, len(f), 'frames')
