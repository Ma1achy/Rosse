"""hand.py DIR: light of the planet as marched ground and as a lit ball, at 299 radii, by phase angle."""
import json, sys
import numpy as np
d = sys.argv[1]
for ph in (30, 80, 120):
    g = np.fromfile(f'{d}/h{ph}g.gnd.f32', 'f4').reshape(48, 48, 7)[..., :3].astype('f8'); k = 2 * np.tan(.006) / 48; G = g.sum((0, 1)) * k * k
    q = next(x for x in json.load(open(f'{d}/h{ph}d.discs.json'))['discs'] if x['what'] == 'home planet'); a = np.arccos(np.clip(-np.dot(q['dir'], q['sun']), -1, 1)); D = np.array(q['rgb']) * 2 / 3 * (np.sin(a) + (np.pi - a) * np.cos(a)) / np.pi * np.pi * q['radius'] ** 2
    print(ph, 'ground', G, 'disc', D, 'disc / ground', (D / G).round(2))
