"""Designed forms and their kin: each row one maker, the first is the one used in the pond or the sea, the rest are seeds 1 to 8 in order, none taken out. relatives.py <out.png>"""
import sys
import numpy as np
import label
from scope import *; from small_life import *
ROWS = [('pennate', 86), ('centric', 74), ('ciliate', 205), ('desmid', 230), ('armoured', 40), ('horned', 150), ('chain', 19), ('plate', 84)]
def main(out, w=260, h=195):
    ims = []
    for name, size in ROWS:
        for k in range(9):
            lo, hi = KINDS[name]['size']; s = size if k == 0 else lo + (hi - lo) * u01(900, k, 1); field = {'chain': 14., 'armoured': 2.4, 'centric': 1.7}.get(name, 1.5) * (s if name == 'chain' else max(s, 1)); field = field * ({'armoured': 1.6, 'centric': 1.14}.get(name, 1)); field = field * (1.15 if name == 'horned' else 1); v = View(field, w, h, na=.8, planes=1); Things(v, 5 if k == 0 else 900 + k).put(name, 0, 0, .35, s, 0, k + 1); ims.append(label.label(v.picture('dark', per=500, gain=1.6) ** .85, field * 1e-6, name if k == 0 else f'seed {k}', scale=12))
    label.grid(ims, 9, 5).save(out)
if __name__ == '__main__': main(sys.argv[1])
