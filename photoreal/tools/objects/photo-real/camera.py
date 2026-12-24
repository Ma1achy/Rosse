#!/usr/bin/env python3
"""Shared part: the camera. Linear light in, a picture out. Usage: camera.py in.f32 out.png [stops] [white]
Order as in a real one: lens glare and fall-off, exposure, white balance, sensor noise, film curve, 8 bits."""
import sys
import numpy as np
from PIL import Image

LUM = np.array([.2126, .7152, .0722], np.float32)


def load(path):
    b = np.fromfile(path, np.uint8)
    w, h = np.frombuffer(b[:8].tobytes(), np.uint32)
    f = np.frombuffer(b[8:].tobytes(), np.float32); n = int(h) * int(w) * 3
    load.light = f[n:n + 3].copy() if len(f) >= n + 3 else None; return f[:n].reshape(h, w, 3).copy()


def blur(a, s):
    f = np.fft.rfft2(np.pad(a, ((0, 0),) * a.ndim)) if a.ndim == 2 else None
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), a.shape).astype(np.float32)


def glare(x, share=.018):
    """A good lens throws 1 to 3 % of the light away from its place: half close by, half over the whole frame."""
    h, w = x.shape[:2]; o = np.zeros_like(x)
    m = np.pad(x, ((h // 4,) * 2, (w // 4,) * 2, (0, 0)), mode='reflect')
    for c in range(3):
        g = .5 * blur(m[..., c], w * .004) + .3 * blur(m[..., c], w * .02) + .2 * blur(m[..., c], w * .12)
        o[..., c] = g[h // 4:h // 4 + h, w // 4:w // 4 + w]
    return x * (1 - share) + o * share


def falloff(x, lens=28.):
    """cos^4 falls hard on paper; real wide lenses and raw converters leave about half of it."""
    h, w = x.shape[:2]; yy, xx = np.mgrid[:h, :w]; r2 = ((xx - w / 2) ** 2 + (yy - h / 2) ** 2) * (36. / w / lens) ** 2
    return x * ((1 + r2) ** -.8)[..., None].astype(np.float32)


def curve(x):
    """What a camera's own picture does: middle grey .18 stays, contrast about 1.7 round it, a toe that lets the deepest shade go black, a long shoulder to white."""
    c, w, k = 1.70, 5.5, .82; x = np.maximum(x - .0045, 0) * (.18 / .1755); t = .18 * (np.maximum(x, 1e-7) / .18) ** c
    return np.clip(t * (1 + t / w ** 2) / (k + t) * (k + .18) / (1 + .18 / w ** 2), 0, 1)


def develop(x, stops=0., white=.75, lens=28., noise=.0035, seed=1, light=None, gain=None):
    x = np.nan_to_num(np.maximum(x, 0)); x = falloff(glare(x), lens)
    l = x @ LUM; key = np.exp(np.mean(np.log(l + 1e-6)))
    # the meter: middle of the frame's light to a middle grey, but the brightest part keeps its texture
    e = min(.21 / key, .95 / np.percentile(l, 98.5)) * 2. ** stops if gain is None else gain; develop.gain = e; x = x * e
    t = light if light is not None else np.ones(3, np.float32); t = t / (t @ LUM); x = x / (1 + white * (t - 1))
    r = np.random.default_rng(seed); g = r.normal(size=x.shape).astype(np.float32); x = np.maximum(x + g * np.sqrt(noise ** 2 * .1 + noise * .02 * x), 0)
    # the shoulder works on brightness first, then pulls strong lights toward white, so colour does not break
    y = curve(x); l = (x @ LUM)[..., None]; k = curve(l) / np.maximum(l, 1e-6); y = .32 * y + .68 * np.clip(x * k, 0, 1)
    return y


def srgb(y): return np.where(y <= .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)


if __name__ == '__main__':
    a = sys.argv; x = load(a[1]); y = develop(x, float(a[3]) if len(a) > 3 else 0., float(a[4]) if len(a) > 4 else .75, light=load.light)
    Image.fromarray((np.clip(srgb(y), 0, 1) * 255 + .5).astype(np.uint8)).save(a[2])
