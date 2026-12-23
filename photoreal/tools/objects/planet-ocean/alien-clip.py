"""Frames to a clip, all exposed like the first. python3 alien-clip.py OUT.mp4 FPS DIR:NAME[:EV[:WB]] ... Neighbouring pieces melt into each other over half a second."""
import sys, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
from develop import load, develop
def one(q): f, card, ev, wb, keep = q; L, c, px = load(f); return develop(L, card, px, ev, wb, True, fixed=dict(keep)).astype('f4')
def piece(a, pool):
    d, n, *q = a.split(':'); ev, wb = (float(q[0]) if q else 0.), (float(q[1]) if len(q) > 1 else .5); F = sorted(glob.glob(f'{d}/{n}-????.lin')); L, card, px = load(F[0]); keep = {}; develop(L, card, px, ev, wb, True, fixed=keep)
    return pool.map(one, [(f, card, ev, wb, keep) for f in F])
if __name__ == '__main__':
    out, fps = sys.argv[1], int(sys.argv[2]); r = np.random.default_rng(0); m = fps // 2; tail = []; p = None; pool = ProcessPoolExecutor(4)
    def put(im):
        global p
        if p is None: p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.shape[1]}x{im.shape[0]}', '-r', str(fps), '-i', '-', '-vf', 'scale=960:-2:flags=area', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        p.stdin.write(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1').tobytes())
    for a in sys.argv[3:]:
        im = list(piece(a, pool)); k = min(len(tail), len(im))
        for i in range(k): u = (i + 1) / (k + 1); put(tail[i] * (1 - u) + im[i] * u)
        body = im[k:]; tail = body[-m:] if a is not sys.argv[-1] else []
        for x in body[:len(body) - len(tail)]: put(x)
    p.stdin.close(); p.wait()
