"""What jumps from frame to frame. For blocks of 8 x 8 pixels: how far a frame lies from the geometric mean of the ones before and after (steady fading gives nothing), in % of brightness.
python3 flicker.py DIR"""
import sys, glob, numpy as np, camera as P
Y = P.RGB.T @ np.array([.2126, .7152, .0722]); f = sorted(glob.glob(sys.argv[1] + '/*.lin')); a = []
for p in f: L = P.load(p)[0] @ Y; h, w = L.shape; a.append(L[:h // 8 * 8, :w // 8 * 8].reshape(h // 8, 8, w // 8, 8).mean((1, 3)))
a = np.array(a); sun = (a > 100 * np.median(a, (1, 2), keepdims=True)); near = sun.any(0)      # blocks the star's disc crosses are left out
a = a[:, ~near][:, None, :]; e = 100 * np.abs(a[1:-1] / np.sqrt(a[2:] * a[:-2]) - 1); print(f'{near.sum()} blocks left out where the star itself passes'); print(f'jump a frame: median {np.median(e):.2f} %, 95 in 100 below {np.percentile(e, 95):.2f} %, worst frame {np.argmax(e.mean((1, 2))) + 1} at {e.mean((1, 2)).max():.2f} % on average; whole picture {100 * np.abs(a.mean((1, 2))[1:-1] / np.sqrt(a.mean((1, 2))[2:] * a.mean((1, 2))[:-2]) - 1).max():.2f} % at most')
