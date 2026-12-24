"""movie.py OUT.mp4 GAIN frame.raw...: develops frames with one exposure (GAIN, or frame:N to take it from frame N) and joins them at 24 a second. Prints the largest jump between neighbours beside the usual one."""
import sys, os, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film'))
import develop as D
def one(a):
    i, p, g = a; im, m = D.load(p); return D.develop(im, D.Film(white=m['white'], gain=g, seed=i, grain=.004))
if __name__ == '__main__':
    out, g, F = sys.argv[1], sys.argv[2], sorted(sys.argv[3:])
    if g.startswith('frame:'): im, m = D.load(F[int(g[6:])]); g = D.exposure(im, D.Film(zone=.15))
    g = float(g); h, w = one((0, F[0], g)).shape[:2]
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    last, J = None, []
    with ProcessPoolExecutor(2) as ex:
        for o in ex.map(one, [(i, p, g) for i, p in enumerate(F)], chunksize=2):
            ff.stdin.write(o.tobytes()); s = o[::4, ::4].astype(float)
            if last is not None: J.append(np.abs(s.mean() - last.mean()))
            last = s
    ff.stdin.close(); ff.wait(); J = np.array(J); print(f'{len(F)} frames, gain {g:.4g}; change of mean brightness between neighbours: usual {np.median(J):.2f}, largest {J.max():.2f} of 255 at frame {J.argmax() + 1}')
