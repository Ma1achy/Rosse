"""The display curve as one small table for the engine: lut.py OUT.bin [cells]. Input: light after exposure and daylight balance; each axis is log2, from 9 stops under middle grey to 6.5 over. Output: screen values, 16-bit halves, RGBA.
A shader does: u = clamp((log2(max(rgb, 1e-9) / 0.18) + 9.0) / 15.5, 0, 1); colour = textureSampleLevel(lut, s, u * (n - 1) / n + 0.5 / n, 0).  Prints how far the table is from the full curve."""
import sys, numpy as np, develop as D
LO, SPAN = -9., 15.5
def bake(n, f=None): g = .18 * 2 ** (np.linspace(0, 1, n) * SPAN + LO); b, y, r = np.meshgrid(g, g, g, indexing='ij'); return D.screen(D.curve(np.stack([r, y, b], -1).reshape(-1, 1, 3), f or D.Film())).reshape(n, n, n, 3)
def look(T, x):
    n = len(T); u = np.clip((np.log2(np.maximum(x, 1e-9) / .18) - LO) / SPAN, 0, 1) * (n - 1); i = np.minimum(u.astype(int), n - 2); f = u - i; o = 0
    for k in range(8): c = [(k >> a) & 1 for a in range(3)]; w = np.prod([f[..., a] if c[a] else 1 - f[..., a] for a in range(3)], 0); o = o + w[..., None] * T[i[..., 2] + c[2], i[..., 1] + c[1], i[..., 0] + c[0]]
    return o
def error(T, seed=0):
    g = np.random.default_rng(seed); y = .18 * 2 ** g.uniform(-6, 5, (60000, 1)); c = np.exp(g.normal(0, .55, (60000, 3))); x = y * c / (c @ D.LUM)[:, None]; e = np.abs(look(T, x) - D.screen(D.curve(x[:, None], D.Film()))[:, 0]); return float(e.mean()), float(np.percentile(e, 99.9))
if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 33; T = bake(n); m, w = error(T); print(f'{n}^3 cells, {n ** 3 * 8 / 1024:.0f} KB; mean error {m * 255:.2f}, 99.9 % under {w * 255:.1f} of 255'); np.concatenate([T, np.ones((n, n, n, 1))], -1).astype('<f2').tofile(sys.argv[1])
