"""Watches a flight for jumps: python3 watch.py FOLDER. Works on the linear frames, so exposure cannot hide or add anything.
For every frame: change of the whole picture's log brightness; and how far each of 16 x 9 tiles departs from the mean of the frames before and after it
(steady motion cancels to first order, a pop or a flicker does not). Prints the worst frames."""
import glob, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
def tiles(f):
    b = np.memmap(f, 'u1'); w, h = np.frombuffer(b[:8].tobytes(), '<u4'); I = np.frombuffer(b[8:].tobytes(), '<f4').reshape(h, w, 6)[..., :3] @ [.2126, .7152, .0722]; k = float(open(f + '.key').readline()); I = np.log2(np.maximum(I / k, 1e-3)); h9, w16 = h // 9, w // 16
    return I[:h9 * 9, :w16 * 16].reshape(9, h9, 16, w16).mean((1, 3)), I[::1].mean(), np.abs(np.diff(I, axis=0)).mean()
if __name__ == '__main__':
    fs = sorted(glob.glob(sys.argv[1] + '/*.lin'))
    with ProcessPoolExecutor(4) as ex: v = list(ex.map(tiles, fs, chunksize=4))
    T = np.array([a[0] for a in v]); M = np.array([a[1] for a in v]); G = np.array([a[2] for a in v]); d = np.abs(np.diff(M)); s = np.abs(T[1:-1] - .5 * (T[:-2] + T[2:])); q = s.reshape(len(s), -1); worst = q.max(1); med = np.median(q, 1)
    print(f'{len(fs)} frames; whole picture: largest change {d.max():.3f} stops at {fs[int(d.argmax()) + 1][-8:-4]}, median {np.median(d):.4f}')
    print(f'tiles against their neighbours in time: median {np.median(med):.4f}, 99 % {np.percentile(q, 99):.3f}, largest {worst.max():.3f} stops')
    for i in np.argsort(-worst)[:8]: j = np.unravel_index(q[i].argmax(), (9, 16)); print(f'  frame {fs[i + 1][-8:-4]}: {worst[i]:.3f} at row {j[0]} column {j[1]}, median tile {med[i]:.4f}')
    print('grain between rows, first and last:', G[:3].round(3), G[-3:].round(3))
