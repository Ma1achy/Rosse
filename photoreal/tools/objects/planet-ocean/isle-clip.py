"""python3 isle-clip.py DIR NAME OUT.mp4 [fps] [zone]: frames of `isle clip` to a film. Exposure follows the light slowly, as an eye does, with no step where the lens goes under."""
import sys, glob, os, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cinematic-light')); import develop as D
from PIL import Image; from scipy.ndimage import gaussian_filter1d
d, n, out = sys.argv[1:4]; fps = sys.argv[4] if len(sys.argv) > 4 else '24'; zone = float(sys.argv[5]) if len(sys.argv) > 5 else 0.; F = sorted(glob.glob(f'{d}/{n}-????.npy')); g, z = [], []
for f in F: a = np.load(f)[::3, ::3].astype(float); g.append(D.exposure(a, D.Film(zone=zone))); z.append(float(open(f[:-4] + '.txt').read().split()[0]))
g = np.exp(gaussian_filter1d(np.log(np.array(g)), 9 if len(g) > 30 else 1, mode='nearest')); wet = gaussian_filter1d((np.array(z) < 0).astype(float), 8 if len(g) > 30 else 1, mode='nearest')
for i, f in enumerate(F): Image.fromarray(D.develop(np.load(f), D.Film(gain=float(g[i]), white='living', warm=float(.5 * wet[i]), light=(.35, .85, 1.), seed=i))).save(f[:-4] + '.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fps, '-i', f'{d}/{n}-%04d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True); print(out, len(F), 'frames')
