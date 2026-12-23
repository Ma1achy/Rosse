"""Puts the galaxy, the system's own bodies and the planet together: out = planet + through x (sky + discs). Linear, in the home star's light.

    python3 compose.py BASE            writes BASE.lin.f32 (h, w, 3)
"""
import json, sys, os
import numpy as np

def compose(base, sky_file=None):
    d = json.load(open(base + '.discs.json')); w, h = d['size']
    sky = np.fromfile((sky_file or base) + '.sky.f32', 'f4').reshape(h, w, 4)[..., :3].astype('f8') / d['unit']
    k = np.tan(d['fov'] / 2) / (h / 2); f, r, u = (np.array(d[a]) for a in ('fwd', 'right', 'up'))
    for q in ([] if d.get('away') else d['discs']):
        D, S = np.array(q['dir']), np.array(q['sun']); z = D @ f
        if z <= 0: continue
        x, y = D @ r / z / k + w / 2, h / 2 - D @ u / z / k; R = q['radius'] / k; rgb = np.array(q['rgb'])
        if x < -R - 9 or y < -R - 9 or x > w + R + 9 or y > h + R + 9: continue
        if R < 1.5:                                                     # a point: its light, shared as the stars' is
            ph = np.arccos(np.clip(-D @ S, -1, 1)); lit = 1 if q['what'] == 'star' else 2 / 3 * (np.sin(ph) + (np.pi - ph) * np.cos(ph)) / np.pi
            e = rgb * lit * np.pi * R * R; X, Y = np.meshgrid(np.arange(int(x) - 4, int(x) + 5), np.arange(int(y) - 4, int(y) + 5)); g = np.exp(-((X + .5 - x) ** 2 + (Y + .5 - y) ** 2) / (2 * .6 ** 2)); g /= g.sum()
            ok = (X >= 0) & (Y >= 0) & (X < w) & (Y < h); np.add.at(sky, (Y[ok], X[ok]), g[ok][:, None] * e)
        else:
            x0, x1, y0, y1 = max(0, int(x - R - 2)), min(w, int(x + R + 3)), max(0, int(y - R - 2)), min(h, int(y + R + 3)); acc = np.zeros((y1 - y0, x1 - x0, 3)); cov = np.zeros((y1 - y0, x1 - x0))
            for a in (.125, .375, .625, .875):
                for b in (.125, .375, .625, .875):
                    X, Y = np.meshgrid((np.arange(x0, x1) + a - x) / R, (y - np.arange(y0, y1) - b) / R); q2 = X * X + Y * Y; on = q2 < 1; Z = np.sqrt(np.maximum(1 - q2, 0))
                    n = X[..., None] * r + Y[..., None] * u - Z[..., None] * D; s = (.4 + .6 * Z) / .8 if q['what'] == 'star' else np.maximum(n @ S, 0); acc += (on * s)[..., None] * rgb / 16; cov += on / 16
            sky[y0:y1, x0:x1] = sky[y0:y1, x0:x1] * (1 - cov[..., None]) + acc
    if d['ground'] and os.path.exists(base + '.gnd.f32'):
        g = np.fromfile(base + '.gnd.f32', 'f4').reshape(h, w, 7).astype('f8'); return g[..., :3] + g[..., 3:6] * sky, d, g[..., 6]
    return sky, d, None
if __name__ == '__main__':
    for b in sys.argv[1:]: compose(b)[0].astype('f4').tofile(b + '.lin.f32')
