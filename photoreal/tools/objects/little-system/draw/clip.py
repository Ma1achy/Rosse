"""clip.py DIR STILL PLATE OUT.mp4 ev : develops the frames of a film alike and joins them, 24 a second.
STILL is the first moment drawn with as few paths as the frames and the same luck; PLATE the same moment with many. What has not changed since then has the same grain in frame and STILL,
so PLATE + (frame - STILL) is clean there, and only what moves keeps some grain."""
import sys, glob, subprocess, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy import ndimage as nd
from prints import show, read
d, still, plate, out, ev = sys.argv[1:6]; S, P = read(still), read(plate)
def one(f):
    o = f[:-4] + '.png'
    D = read(f) - S; h = D.shape[0]; w = lambda x: nd.uniform_filter(x, 5); g = lambda x: nd.gaussian_filter(x, (3, 3, 0)); m = nd.binary_dilation(w(np.abs(D).max(2)) > .30 * w(P.max(2)) + 1e-4, iterations=2)[:, :, None]; a = np.maximum(P + D, 0)
    for y0, y1, n in ((0, int(.70 * h), 3), (int(.70 * h), h, 5)): a[y0:y1] = nd.median_filter(a[y0:y1], size=(n, n, 1))  # what moves: grain out, near things more
    a = np.where(m, a, np.maximum(P + g(D * ~m) / np.maximum(g((~m).astype(float)), 1e-3), 0))  # what stands still, under changing light: the clean plate and a smooth change
    show(a, ['ev=' + ev, 'grain=0'])[0].save(o)
if __name__ == '__main__':
    F = sorted(glob.glob(d + '/*.f32'))
    with ProcessPoolExecutor(4) as x: list(x.map(one, F))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', d + '/%04d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], check=True)
