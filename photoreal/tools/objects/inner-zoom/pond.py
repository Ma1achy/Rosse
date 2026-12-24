"""A drop of pond water between two glasses. pond.py <out.png> [w h] [mode] [t]"""
import math, sys, numpy as np
from scope import *; from small_life import *; import label
def dirt(v, seed, n, r=(1., 9.)):
    """Waste: crumbs of leaf and mud, clumps of the dead."""
    for i in range(n):
        x, y = (u01(seed, i, 1) - .5) * v.field, (u01(seed, i, 2) - .5) * v.field * v.H / v.W; R = r[0] + (r[1] - r[0]) * u01(seed, i, 3) ** 4; w = v.at(x, y, 0, R * 1.5, (u01(seed, i, 4) - .5) * 40)
        if w: q = np.hypot(w[1], w[2]) / R + .35 * fbm(w[1] / R * 1.6, w[2] / R * 1.6, seed + i, 3); t = np.maximum(1 - q, 0) * R * .8; v.add(w, .06, t, DUST, .10)
def pond(W, H, mode='dark', field=1500.):
    v = View(field, W, H, na=.65, planes=7, deep=22); th = Things(v, 5); A = [('thread', -120, 330, .16, 30, 3), ('thread', 420, -390, -.55, 26, -6), ('thread', -500, 300, 1.05, 22, 12), ('colony', -430, -60, 0, 235, 0), ('ciliate', 170, 40, .5, 205, 0), ('desmid', -110, -210, .7, 230, 0), ('desmid', 470, 210, 2.5, 175, 0), ('plate', 60, 235, .3, 84, 0), ('plate', 610, -40, 1.3, 62, -4), ('beads', -330, 230, .9, 5.2, 0), ('beads', 330, -170, 2.0, 4.8, 4), ('pennate', -640, 260, 1.1, 115, 0), ('pennate', 290, 300, .2, 86, 2), ('pennate', -270, -330, 2.2, 98, -3), ('pennate', 40, -90, 2.6, 60, 1), ('centric', -610, -330, 0, 74, 0), ('ciliate', -560, 90, 2.1, 90, -12), ('ciliate', 590, 380, 3.6, 110, 14), ('armoured', 210, -290, 1.0, 40, 0), ('armoured', -190, 90, 4.0, 36, 6)]
    for i, (k, x, y, a, s, z) in enumerate(A): th.put(k, x, y, a, s, z, i + 1)
    for c, (cx, cy, n) in enumerate(((-250, 330, 34), (480, -300, 30), (330, 260, 16), (-600, -210, 18))):                 # life gathers where there is something to eat
        for i in range(n): a, r = 6.28 * u01(8, c, i, 1), 95 * math.sqrt(u01(8, c, i, 2)); th.put(('pennate', 'whip', 'whip', 'pennate', 'armoured')[i % 5], cx + r * math.cos(a), cy + r * math.sin(a), 6.28 * u01(8, c, i, 3), (30 + 45 * u01(8, c, i, 4)) if i % 5 in (0, 3) else (22 + 12 * u01(8, c, i, 4)) if i % 5 == 4 else None, (u01(8, c, i, 5) - .5) * 26, 40 + 50 * c + i)
    for (x, y, R) in ((-250, 335, 90), (470, -305, 110), (340, 262, 46), (-610, -215, 60)):
        w = v.at(x, y, 0, R * 1.7, 4); q = np.hypot(w[1], w[2]) / R + .55 * fbm(w[1] / R * 2.2, w[2] / R * 2.2, int(R), 5); v.add(w, .03, np.maximum(1 - q, 0) * R * .16 * (1 + .8 * fbm(w[1] / 7, w[2] / 7, 77, 4)), DUST, .05)
    for i in range(130): th.put('whip', (u01(6, i, 1) - .5) * field, (u01(6, i, 2) - .5) * field * H / W, 6.28 * u01(6, i, 3), None, (u01(6, i, 4) - .5) * 44, 100 + i)
    for i in range(int(2600)): th.put('rod', (u01(7, i, 1) - .5) * field, (u01(7, i, 2) - .5) * field * H / W, 6.28 * u01(7, i, 3), None, (u01(7, i, 4) - .5) * 44, 400 + i)
    dirt(v, 9, 420, (1., 16.)); return v.picture(mode, per=500, gain=1.6)
if __name__ == '__main__':
    o = sys.argv[1]; W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1200, 800); m = sys.argv[4] if len(sys.argv) > 4 else 'dark'
    label.label(pond(W, H, m) ** (.8 if m == 'dark' else 1), 1500e-6, {'dark': 'light microscope, dark field', 'dic': 'light microscope, interference contrast', 'bright': 'light microscope, bright field'}[m], 'a drop of pond water: green threads, a rolling colony, desmids, diatoms, a hunter with cilia').save(o)
