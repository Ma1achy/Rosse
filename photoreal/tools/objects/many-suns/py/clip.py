"""Frames of light to a clip, exposed as a slow hand on the camera would: python3 clip.py DIR OUT.mp4 fps=24 fov=62 ev=-4 follow=.85 [wb= tele= stars=]
follow: 1 keeps a white card equally bright all through; 0 never moves the exposure; the change is smoothed over half a second."""
import sys, os, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'one-world', 'world')); import develop as W
def one(a): f, ev, kv = a; W.D.save(W.picture(f, ev=ev, wb=kv.get('wb', 5500.), fov=kv['fov'], stars=kv.get('stars', 0.), key=kv['key'], tele=kv.get('tele', 0.)), f + '.png')
if __name__ == '__main__':
    kv = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}; F = sorted(glob.glob(sys.argv[1] + '/*.lin')); L = np.log2([float(open(f + '.key').readline()) for f in F]); r = kv.get('fps', 24); w = np.hanning(int(r / 2) | 1 if r > 3 else 3) + 1e-6; p = len(w) // 2; S = np.convolve(np.pad(L, p, 'edge'), w / w.sum(), 'valid'); m = L.max(); kv['key'] = 2.**-m
    ev = kv.get('ev', 0) + kv.get('follow', .85) * (m - S); print('stops the exposure moves:', np.ptp(ev).round(1))
    with ProcessPoolExecutor(3) as e: list(e.map(one, [(f, x, kv) for f, x in zip(F, ev)]))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(r), '-pattern_type', 'glob', '-i', sys.argv[1] + '/*.lin.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', sys.argv[2]], check=True)
