"""What a covered pixel costs, counted, and what the cheap settings change. python3 cost.py SNAPSHOT.npz [radio]"""
import sys, time
import numpy as np
import scenes, radio
from march import render, flat, blocks


def setup(path, kind):
    if kind == 'radio': S = radio.load(path); v = radio.light(S, (.3, 1, .2), 1.2); return np.concatenate([v, np.zeros(v.shape[:3] + (1,), np.float32)], -1)
    z = np.load(path); L = scenes.lines(z['light'].astype(np.float32)); return np.concatenate([L, np.zeros((1,) + L.shape[1:], np.float32)]).transpose(1, 2, 3, 0).astype(np.float32)


def pack(v):
    """8 bits a channel on a logarithmic scale over 6.5 decades: what a small texture would hold."""
    m = v.max((0, 1, 2)); m[m == 0] = 1; q = np.round(np.clip(1 + np.log10(np.maximum(v / m, 1e-9)) / 6.5, 0, 1) * 255); return np.where(q > 0, 10**((q / 255 - 1) * 6.5), 0).astype(np.float32) * m


if __name__ == '__main__':
    v = setup(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''); nz, ny, nx, nc = v.shape; cam, half = flat([nx / 2, ny / 2, nz / 2], [.3, 1, .2], [0, 0, 1], nx * 1.); W, H = 960, 540; r = lambda a, step, cubic, mask: render(a, (0,) * (nc - 1), cam, W, H, 1, step, cubic, half, mask)
    full = r(v, .6, True, blocks(v)); lum = full.sum(-1); top = np.percentile(lum[lum > 0], 99.5); eps = 1e-6 * v[..., :3].max(); m = blocks(v, eps); one = np.zeros_like(v[..., :2]); one[..., 0] = 1
    for name, a, step, cubic, mask in (('reference', v, .6, True, blocks(v)), ('default', pack(v), 1., True, m), ('cheap', pack(v), 1.6, False, blocks(v, 20 * eps))):
        im = r(a, step, cubic, mask).sum(-1); n = render(one, (0,), cam, W, H, 1, step, False, half, mask)[..., 0] / step; lit = lum > 1e-3 * top; d = np.abs(im - lum)[lit] / np.maximum(lum[lit], .02 * top); print('%-10s step %.1f cells, reads a sample %d, blocks kept %.2f, samples on a lit pixel: mean %.0f, 95%% %.0f; difference from reference: median %.3f, 95%% %.3f' % (name, step, 8 if cubic else 1, mask.mean(), n[lit].mean(), np.percentile(n[lit], 95), np.median(d), np.percentile(d, 95)))
    print('cells %d, one rgba8 texture %.1f MB, kept blocks only %.1f MB' % (nx * ny * nz, nx * ny * nz * 4 / 1e6, nx * ny * nz * 4 * m.mean() / 1e6))
