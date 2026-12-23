"""check_gpu.py <view> <dir> [frames of the first read]: the light shared-spread.wgsl published under software WebGPU (replay/gpu.js) against this folder's own sum over the same rays. 256 x 256 px."""
import sys, os, numpy as np, scene as S, psf as M
v, d = sys.argv[1:3]; early = int(sys.argv[3]) if len(sys.argv) > 3 else 1; S.W = S.HH = 256; B = np.fromfile(f'{S.SC}/{v}.blue', '<u2')[:4096].reshape(64, 64); n = 128; cy, cx = np.mgrid[:n, :n]; y, x = np.mgrid[:256, :256] + .5
spot = lambda a: np.where(np.abs(a) < 1, 4 - a * a * (6 - 3 * np.abs(a)), np.maximum(2 - np.abs(a), 0) ** 3) / 6; top = np.zeros((256, 256, 4)); bot = np.zeros((256, 256, 1)); out = {}
turn = lambda j, k, b: (M.halton(j + 1, b) + (B[(cy + (0, 41, 13)[k]) % 64, (cx + (0, 23, 47)[k]) % 64] + .5) / 4096) % 1
for j in range(16):
    p, u, w = (turn(j, k, b) for k, b in enumerate((5, 2, 3))); X, Y = 2 * (cx + u), 2 * (cy + w); V = S.rays(v, X, Y, p, x=.12 if j == 0 else .03, y=1, fp=2)[..., :4].astype(float)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): ky, kx = np.mgrid[:256, :256] // 2 + np.array([a, b])[:, None, None]; ok = (ky >= 0) & (kx >= 0) & (ky < n) & (kx < n); q, r = np.clip(ky, 0, n - 1), np.clip(kx, 0, n - 1); dx, dy = X[q, r] - x, Y[q, r] - y; g = (ok * (spot(dx) * spot(dy) + .02 * np.exp(-(dx * dx + dy * dy) / 2 / 1.19 ** 2)))[..., None]; top += g * V[q, r]; bot += g
    out[j + 1] = top / bot
c = slice(4, -4)
for f in (early, 16):
    g = np.fromfile(f'{d}/{v}.f{f}', 'f4').reshape(256, 256, 4); e = np.abs(g - out[f])[c, c]; m = out[f][c, c].mean((0, 1)); print(v, f, 'frames: median difference / mean', np.round(np.median(e, (0, 1)) / m, 4), 'mean', np.round(e.mean((0, 1)) / m, 4), 'ratio of means', np.round(g[c, c].mean((0, 1)) / m, 4))
