"""Films: the solver runs and every so often its light is photographed. python3 clip.py young|tail|front OUT.mp4 N T0 DT FRAMES [seed]"""
import os, subprocess, sys, time
import numpy as np
import scenes, yso, radio, develop as D
from flow import *
from march import render, flat


def young(s, W, H, look={}):
    f = s.f; L = scenes.lines(f.light); nz, ny, nx = L.shape[1:]; r = np.sqrt(((np.arange(ny) + .5) / ny * 2 - 1)[None, :]**2 + ((np.arange(nz) + .5) / nz * 2 - 1)[:, None]**2); w = np.clip((1 - r) / .3, 0, 1)[..., None]; w = w * w * (3 - 2 * w); v = np.concatenate([(L * w * f.dx).transpose(1, 2, 3, 0), np.zeros(L.shape[1:] + (1,), np.float32)], -1).astype(np.float32)
    cam, half = flat([nx / 2, ny / 2, nz / 2], [.26, 1, 0], [.12, 0, 1], nx * .97); im = render(v, (0, 0, 0), cam, W, H, 1, .8, True, half); rgb = im[..., :1] * D.HA + im[..., 1:2] * D.S2 + im[..., 2:3] * D.O3; look.setdefault('e', 1.3 / np.percentile(rgb.max(-1), 99.)); look.setdefault('bg', yso.field(W, H, 3)); return D.glare(rgb * look['e'], reach=240) + look['bg']


def tail(s, W, H, look={}):
    q = s.f.q; S = dict(p=q[P], yld=q[YLD], loss=q[LOSS], bx=q[BX], by=q[BY], bz=q[BZ]); n = np.array([.17, .25, .95]); v = np.concatenate([radio.light(S, n, 1.5), np.zeros(q.shape[1:] + (1,), np.float32)], -1); nx, ny, nz = s.f.nx, s.f.ny, s.f.nz
    cam, half = flat([nx / 2, ny / 2, nz / 2], n, [0, 1, 0], nx * 1.); im = render(v, (0, 0, 0), cam, W, H, 1, .8, True, half); c = radio.colour(im); look.setdefault('e', 1.1 / np.percentile(c.max(-1), 98.5)); look.setdefault('bg', yso.field(W, H, 3) * .4); return D.glare(c * look['e'], core=1.6, wing=.08, reach=240) + look['bg']


if __name__ == '__main__':
    kind, out, n, t0, dt, N = sys.argv[1], sys.argv[2], *[float(x) for x in sys.argv[3:7]]; seed = int(sys.argv[7]) if len(sys.argv) > 7 else 12; W, H = 1280, {'young': 416, 'tail': 640, 'front': 720}[kind]
    s = scenes.YoungStar(n=int(n), seed=seed, length=64., n0=2500., amb=.05, wide=.28) if kind == 'young' else scenes.BentTail(n=int(n), seed=seed) if kind == 'tail' else scenes.Front(n=int(n), seed=seed); shot = tail if kind == 'tail' else young; look = {}
    while s.f.t < t0: s.step()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(N)):
        while s.f.t < t0 + k * dt: s.step()
        im = np.clip(D.film(shot(s, W, H, look)) * 255 + np.random.default_rng(1).random((H, W, 1)), 0, 255).astype(np.uint8); p.stdin.write(im.tobytes()); print(k, '%.2f' % s.f.t, flush=True) if k % 20 == 0 else None
    p.stdin.close(); p.wait()
