"""Full march, fast tables, and thirty times their difference round mid-grey. python3 fastsheet.py OUT.png EXPO FOV BASE ... (BASE-full.lin, BASE-fast.lin of `edge strip`)"""
import sys, numpy as np, film, develop as D
from PIL import Image
rows = []
for b in sys.argv[4:]:
    p = [film.picture(D.load(f'{b}-{k}.lin'), film.key(f'{b}-full.lin'), expo=float(sys.argv[2]), fov=float(sys.argv[3])) for k in ('full', 'fast')]; rows.append(np.concatenate([*p, np.clip(.5 + 30 * (p[1] - p[0]), 0, 1)], 1))
Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(sys.argv[1])
