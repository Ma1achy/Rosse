"""Error against work, from curves.sh: rms brightness error in % by region of four places, averaged. python3 curves.py [OUT.png]"""
import sys, re, numpy as np, score as Q
from PIL import Image, ImageDraw
regs = ['lit side', 'shaded side', 'silver lining', 'backlit body', 'twilight', 'fog from inside']
import os, shutil
def err(tag):
    e = []
    for n in regs:
        pl = Q.R[n][0]; f = f'out/curve/{pl}.{tag}.lin'
        if not os.path.exists(f): continue
        os.makedirs('out/ctmp', exist_ok=True); [shutil.copy(f'out/bench/{pl}.{x}.lin', f'out/ctmp/{pl}.{x}.lin') for x in ('truth', 'map')]; shutil.copy(f, f'out/ctmp/{pl}.x.lin'); s = Q.score(n, 'x', 'out/ctmp'); e.append((abs(s[0]), max(s[1]**2 - s[3]**2, 0)**.5))
    return tuple(np.mean(e, 0)) if e else (np.nan, np.nan)
if __name__ == '__main__':
    print('mean bias and rms (noise of the truth taken off), %')
    for t in ['cold1', 'cold2', 'cold4', 'cold8', 'cold16', 'cold32', 'six1', 'six2', 'six4', 'six8', 'six16', 'six32', 'tol0.1', 'tol0.01', 'tol0.003', 'cell1', 'cell2', 'cell4', 'fine0.25', 'fine0.5', 'fine1', 'fine2', 'near0', 'near1', 'near3', 'near6']: print(f'{t:9s} {err(t)[0]:6.1f} {err(t)[1]:6.1f}')
