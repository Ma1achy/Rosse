"""Synchrotron light of a solved jet, in three radio bands, seen with a beam and laid over the optical sky."""
import os, sys
import numpy as np
from flow import *
from march import render, camera, flat
import develop as D
from synch import age_table
ALPHA = .65; BANDS = (.15, 1.4, 8.)  # GHz, shown as red, green, blue
KB = 4.  # nu_break in GHz = KB / kpc^2 * b / loss^2, from cs = 1000 km/s and n = 0.03 per cm3 at density 1 (field unit 87 microgauss)
_x, _y = [np.asarray(a) for a in age_table(2 * ALPHA + 1)][:2]


def load(path):
    z = np.load(path); d = {k: z[k].astype(np.float32) for k in ('rho', 'p', 'tr', 'loss', 'bx', 'by', 'bz', 'u', 'v', 'w')}; d['yld'] = z['yld'].astype(np.float32) if 'yld' in z.files else d['tr']; d['dx'] = float(z['dx']); d['vref'] = float(z['vref']) if 'vref' in z.files else float(np.percentile(np.abs(d['u'][..., :8]), 99.8)); return d


def light(S, view, kpc=1., pad=.004, beam=0., gmax=6.):
    """Emissivity in each band per cell for direction of view (unit vector from the camera). Field across the line of sight; electrons
    share the pressure of the jet's own gas and have aged by their own history. beam = speed (in c) that U = the inlet's speed stands for: 0 for no beaming."""
    n = np.asarray(view, float) / np.linalg.norm(view); b = [S['bx'], S['by'], S['bz']]; bn = sum(a * k for a, k in zip(b, n)); bp2 = sum(a * a for a in b) - bn * bn; tr = np.clip((S['yld'] - pad) / (1 - pad), 0, 1); e = tr * S['p'] * np.maximum(bp2, 0)**((1 + ALPHA) / 2)
    nb = KB / kpc**2 * np.sqrt(np.maximum(bp2, 1e-8)) / np.maximum(S['loss'], 1e-3)**2; o = np.stack([e * np.interp(np.log10(f / nb), _x, _y).astype(np.float32) for f in BANDS], -1)
    if beam: v = beam * np.clip(np.stack([S['u'], S['v'], S['w']], -1) / S['vref'], -1, 1); g = 1 / np.sqrt(1 - np.minimum((v**2).sum(-1), .995)); dl = 1 / (g * (1 + (v @ n))); o *= np.minimum(dl, gmax)[..., None]**(2 + ALPHA)
    return o.astype(np.float32)


def mirror(S):
    """The other side of the source: turned by 180 degrees, so that it is not a reflection."""
    o = {k: S[k][:, ::-1, ::-1] if k not in ('dx', 'vref') else S[k] for k in S}
    for k in ('bx', 'by', 'u', 'v'): o[k] = -o[k]
    return o


def join(a, b): r = mirror(b); return {k: a[k] if k in ('dx', 'vref') else np.concatenate([r[k], a[k]], -1) for k in a}


def colour(im):
    """Three bands to a picture: a young spectrum comes out blue-white, an old one orange and red. Bands are weighted by nu^alpha so that a fresh source is neutral."""
    e = np.maximum(im[..., :3], 0); i = e.mean(-1, keepdims=True); m = e.max(-1, keepdims=True) + 1e-30; s = e / m; hue = np.stack([s[..., 0], .22 + .70 * s[..., 1]**1.0 * .95 + 0 * s[..., 0], .10 + .95 * s[..., 2]**.8], -1); return hue * m


def host(w, h, at, re_px, mag, q=.8, pa=.6, n=4.):
    """Light of a giant elliptical (Sersic n), colour of old stars."""
    y, x = np.mgrid[0:h, 0:w] + .5; x, y = x - at[0], y - at[1]; c, s = np.cos(pa), np.sin(pa); r = np.sqrt((x * c + y * s)**2 + ((-x * s + y * c) / q)**2 + .6) / re_px; return (mag * np.exp(-7.67 * (r**(1 / n) - 1)))[..., None] * np.array([1., .80, .56])


def picture(vol, cam, w=1600, h=900, half=0., spp=2, expo=None, pct=99.5, cubic=True, gal=None, stars=1., seed=5, wing=.08, px=.6, step=.6, raw=None, soft=0.):
    v = np.concatenate([vol, np.zeros(vol.shape[:3] + (1,), np.float32)], -1); im = render(v, (0, 0, 0), cam, w, h, spp, step, cubic, half)
    if raw: np.save(raw, im.astype(np.float32))
    c = colour(im); lum = c.max(-1); e = expo or 1.1 / np.percentile(lum[lum > lum.max() * 1e-3], pct); bg = D.sky(w, h, px, seed, stars=900, faint=24, bright=12.5, gal=60000); bg = bg / np.percentile(bg.max(-1), 99.7) * .30 * stars
    if gal is not None: bg = bg + gal
    if soft: c = D.conv(c, _g(soft))
    return D.glare(c * e, core=1.6, wing=wing) + D.glare(bg, wing=.05), e


def _g(s): n = int(4 * s) | 1; y, x = np.indices((2 * n + 1,) * 2) - n; g = np.exp(-(x * x + y * y) / (2 * s * s)); return (g / g.sum()).astype(np.float32)
