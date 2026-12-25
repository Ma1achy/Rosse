import sys, os, resource; sys.path.insert(0, os.getcwd())
import numpy as np
import lit
from detail import sharpen
from march import camera, render
# The lit cone (views.py litgas) with its volume built slab by slab in float32; the shadows, which need the whole gas, are worked out first. OUT is the volume's file, mapped, so that its pages can be given back.
d, s, tmp = sys.argv[1:4]; peak = lambda w: print(w, 'peak GB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2), flush=True)
z = np.load(f'{s}/lit.npz'); n = z['rho'].astype(np.float32); m = n.shape[0]; c = slice(m // 6, m - m // 6); n = n[c]; dx = float(z['dx']); print('cells', n.shape, 'labels', 'l0' in z.files, flush=True)
if 'l0' in z.files:
    L = [z[k][c].astype(np.float32) for k in ('l0', 'l1', 'l2')]; out = np.zeros(tuple(2 * k for k in n.shape), np.float32); step = 16
    for i in range(0, n.shape[0], step):  # two cells of margin: `up` reads one neighbour, the gradient another
        lo, hi = max(0, i - 3), min(n.shape[0], i + step + 3); q = sharpen(n[None, lo:hi], [a[lo:hi] for a in L], dx, 2, size=.22, amp=1.)[0]; e = min(i + step, n.shape[0]); out[2 * i:2 * e] = q[2 * (i - lo):2 * (e - lo)]; del q
    n = out; del out, L; dx /= 2
peak('gas'); nz, ny, nx = n.shape; Q, kv, axis, open_, soft, U0 = 8., .8, .6, .62, .10, .35
x, y, zz = [((np.arange(k) + .5 - k / 2) * dx).astype(np.float32) for k in (nx, ny, nz)]; x, y = x[None, None, :], y[None, :, None]; cc = (nx / 2, ny / 2, nz / 2); a = np.array([np.sin(axis), 0, np.cos(axis)], np.float32)
use = np.empty_like(n)
for k in range(nz): use[k] = np.minimum(n[k] * n[k] * (x[0]**2 + y[0]**2 + zz[k]**2 + np.float32((1.5 * dx)**2)), 1e3) * 3.
use = lit.shadow(use, cc).astype(np.float32); use *= dx; dust = lit.shadow(n, cc).astype(np.float32); dust *= dx * kv * 2.5; peak('shadows')
g = np.random.default_rng(1); W = [(g.standard_normal(3).astype(np.float32), np.float32(g.random() * 6.28)) for _ in range(14)]
v = np.lib.format.open_memmap(tmp, 'w+', np.float32, n.shape + (8,)); X, Y = [(np.arange(k) + .5) / k * 2 - 1 for k in (nx, ny)]; rim = (np.clip((1 - np.sqrt(X[None, :]**2 + Y[:, None]**2)) / .3, 0, 1)**1.5).astype(np.float32); old, yng = (1., .82, .60), (.93, .97, 1.)
for i in range(0, nz, 8):
    f = slice(i, i + 8); q = n[f]; h = zz[f][:, None, None]; r2 = x * x + y * y + h * h + (1.5 * dx)**2; r = np.sqrt(r2); mu = np.abs(x * a[0] + h * a[2]) / r; th = np.arccos(np.clip(mu, 0, 1)); w = 0
    for b, ph in W: w = w + np.cos((x * b[0] + y * b[1] + h * b[2]) / r * 3.2 + ph)
    mask = 1 / (1 + np.exp((th - open_ * (1 + .06 * w)) / soft)) * np.exp(.28 * w - .28); F = Q * mask * np.exp(-dust[f]) * np.exp(-use[f] / (Q * np.maximum(mask, 1e-3))); U = F / (r2 * q + 1e-9); ne2 = np.minimum(q * q * (U / (U + .02)), F / r2 * 40.); R = np.sqrt(x * x + y * y)
    st = 9. * np.exp(-7.67 * ((r / .9)**.25 - 1)) * .16 / (r + .08) + 1.5 * np.exp(-R / 2.4) * np.exp(-np.abs(h) / .28); mix = np.exp(-R / 1.2); o = np.zeros(q.shape + (8,), np.float32); o[..., 0] = ne2 * dx; o[..., 1] = ne2 * 3.2 * U / (U + U0) * dx; o[..., 7] = kv * q * dx
    for k in range(3): o[..., 2 + k] = st * (old[k] * mix + yng[k] * (1 - mix)) * dx
    v[f] = o * rim[None, ..., None]
v.flush(); del n, use, dust; peak('volume')
from march import lib, ptr, I, F as Fl, PB
B = np.zeros([(k + 7) // 8 for k in (nz, ny, nx)], bool)
for i in range(0, nz, 8): b = np.any(v[i:i + 8] > 0, (0, 3)); b = np.pad(b, [(0, -k % 8) for k in b.shape]); B[i // 8] = b.reshape(B.shape[1], 8, B.shape[2], 8).any((1, 3))
for ax in range(3): B = B | np.roll(B, 1, ax) | np.roll(B, -1, ax)
c = np.array([nx / 2, ny / 2, nz / 2]); i, p = np.radians(56), np.radians(-75); eye = c + nx * 1.75 * np.array([np.sin(i) * np.cos(p), np.sin(i) * np.sin(p), np.cos(i)])
im = render(v, lit.EXT, camera(eye, c, [.12, 0, 1], 27), 1600, 900, 1, 1.3, True, mask=np.ascontiguousarray(B.astype(np.uint8))); peak('picture'); np.savez_compressed(f'{d}/new/litcone.npz', im=im)
z = np.load(f'{d}/old/litcone.npz'); a = z['im'].astype(np.float32) * np.float32(z['scale']); G = lambda m: m.reshape(90, 10, 160, 10).mean((1, 3))
for k in range(8):
    if a[..., k].max() > 0: print('litcone channel', k, 'sum new/old', (im[..., k].sum(dtype=np.float64) / a[..., k].sum(dtype=np.float64)).round(4), 'correlation by pixel', np.corrcoef(a[..., k].ravel(), im[..., k].ravel())[0, 1].round(4), 'at 10 pixels', np.corrcoef(G(a[..., k]).ravel(), G(im[..., k]).ravel())[0, 1].round(4), flush=True)
os.remove(tmp)
