"""Operation counts and single-precision error for the pieces a GPU would run. Counted by hand from the formulas; not timings."""
import json, os
import numpy as np
import observer as O, spectra as S


def f32_error():
    """Largest error in g and in direction over the view ahead (10 000 random rays), computed in 32 bits against 64."""
    r = np.random.default_rng(0); out = {}
    for b in (.5, .9, .99, .9999, 1 - 1e-7):
        a = np.minimum(r.exponential(1 / O.gamma(np.array([b])), 10000), 3.1); p = r.uniform(0, 6.283, 10000); d = np.stack([np.cos(a), np.sin(a) * np.cos(p), np.sin(a) * np.sin(p)], -1); f = np.float32
        n, g = O.to_stars(d, [b, 0, 0]); D = d.astype(f); mu = D[:, 0]; ga = f(1 / np.sqrt((1 - b) * (1 + b)))
        naive = f(1) / (ga * (f(1) - f(b) * mu)); q = f(1 - b); h = (D[:, 1]**2 + D[:, 2]**2) / (f(1) + np.abs(mu)); h = np.where(mu > 0, h, f(1) - mu); good = f(1) / (ga * (q + f(b) * h))
        out[f'{b}'] = dict(naive=float(np.nanmax(np.abs(naive / g - 1))), stable=float(np.max(np.abs(good / g - 1))))
    return out


OPS = {
    'flat-space direction and g': '1 dot, 1 cross-axis length, 1 reciprocal, 9 multiply-adds: about 25',
    'constant switches (powers of g)': '2 exp2, 2 log2: about 10',
    'march, shift known first': 'one extra table blend per material change: about 8 per channel set; no extra bands',
    'stored bands -> eye, 4 per octave, linear': '3 channels x about 5 bands touched x (fetch + multiply-add), weights fetched by log g: about 15 fetch-adds in 5 band layers',
    'line (each)': '1 divide, 3 curve look-ups in one fetch, g^4 = 2 multiplies: about 8',
    'microwave background': '1 look-up by g T',
    'bubble from the bridge': '1 look-up in a 1024-entry table (angle -> sky angle, g) + 12; table: 1024 rays x about 300 steps x 4 x 45 = 55 million, only when speed changes',
    'bubble from outside': '2D table over (angle to flight line, angle about it) for a given place and moment; or about 300 steps x 180 = 54 000 per pixel inside its outline',
    'hole': 'as black-holes.md 3.1; this job adds one boost before it (25)',
    'point star': 'inverse boost 25, light by g T 1 look-up, gain 4: about 35, and no cull before the boost'}
if __name__ == '__main__':
    o = dict(f32=f32_error(), ops=OPS); json.dump(o, open(os.path.join(S.HERE, 'results', 'cost.json'), 'w'), indent=1); print(json.dumps(o, indent=1))
