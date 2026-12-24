"""python3 steady.py CLIP.mp4: does a clip pop or flicker. Prints the mean change from frame to frame in the lower half (0..255) and its
worst jump over the median, and the same for the second difference, which steady motion keeps low."""
import subprocess, sys, numpy as np
for p in sys.argv[1:]:
    d = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'gray', '-vf', 'scale=960:540', '-'], capture_output=True).stdout; a = np.frombuffer(d, 'u1').reshape(-1, 540, 960)[:, 270:].astype('f4'); s = np.abs(np.diff(a, axis=0)).mean((1, 2)); m = a.mean((1, 2)); t = np.abs(np.diff(a, 2, axis=0)).mean((1, 2))
    print(f'{p.split("/")[-1]}: {len(a)} frames, change {np.median(s):.2f}, worst over median {s.max() / np.median(s):.2f}; second difference worst over median {t.max() / np.median(t):.2f}; brightness moves {np.ptp(m) / m.mean():.3f}, worst step {np.abs(np.diff(m)).max() / m.mean():.4f}')
