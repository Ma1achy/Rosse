#!/usr/bin/env python3
"""Numbers a photograph and a rendering can both be asked for. Usage: measure.py picture.png [more ...]
slope: fall of power with frequency (natural pictures: 2.0, one spread 1.5 to 2.6). c2..c128: contrast of detail 2..128 pixels wide
(spread of log light, picture brought to 1600 wide). p1..p99: brightness on screen, 0..255. sat: mean colour strength. kurt: peakedness of
fine detail (natural pictures well over 3)."""
import sys
import numpy as np
from PIL import Image

LUM = np.array([.2126, .7152, .0722])


def smooth(a, s):
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), a.shape)


def numbers(path, box=None):
    im = Image.open(path).convert('RGB')
    if box: im = im.crop([int(v * s) for v, s in zip(box, im.size * 2)])
    if im.width > 1600: im = im.resize((1600, im.height * 1600 // im.width), Image.LANCZOS)
    y = np.asarray(im, float); l = np.where(y / 255 <= .04045, y / 255 / 12.92, ((y / 255 + .055) / 1.055) ** 2.4); g = np.log(l @ LUM + .004); o = {}
    n = min(g.shape); q = g[:n, :n] - g[:n, :n].mean(); w = np.hanning(n); f = np.abs(np.fft.fftshift(np.fft.fft2(q * w * w[:, None]))) ** 2; yy, xx = np.indices(f.shape) - n // 2; r = np.hypot(xx, yy); ks = np.geomspace(4, n * .35, 24); p = [f[(r >= a) & (r < b)].mean() for a, b in zip(ks, ks[1:])]; o['slope'] = -np.polyfit(np.log(np.sqrt(ks[1:] * ks[:-1])), np.log(p), 1)[0]
    last = g
    for s in (2, 4, 8, 16, 32, 64, 128):
        b = smooth(g, s * .4); d = last - b; o[f'c{s}'] = d.std(); last = b
        if s == 2: o['kurt'] = ((d - d.mean()) ** 4).mean() / d.var() ** 2
    v = y @ LUM
    for p in (1, 10, 50, 90, 99): o[f'p{p}'] = np.percentile(v, p)
    m = y.max(-1); o['sat'] = ((m - y.min(-1)) / np.maximum(m, 1)).mean(); return o


if __name__ == '__main__':
    rows = [(p.split('/')[-1][:22], numbers(p)) for p in sys.argv[1:]]; k = list(rows[0][1]); print('| picture | ' + ' | '.join(k) + ' |\n|' + '---|' * (len(k) + 1))
    for n, r in rows: print(f'| {n} | ' + ' | '.join(f'{r[c]:.0f}' if c[0] == 'p' else f'{r[c]:.1f}' if c == 'kurt' else f'{r[c]:.2f}' for c in k) + ' |')
