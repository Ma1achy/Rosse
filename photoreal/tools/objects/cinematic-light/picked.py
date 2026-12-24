"""The chooser's first pick beside the director's own choice, both through the shared step: picked.py CHOOSEDIR OUT.png mine.png place"""
import sys, json, os, subprocess, math
from PIL import Image
import develop as D, choose as C, pairs as P
d, o, mine, place = sys.argv[1:5]; J = json.load(open(f'{d}/{place}.json')); base = json.load(open(f'{d}/{place}.eye')); ims = []
if not os.path.exists(f'{d}/{place}.scene'): subprocess.run(['node', '--max-old-space-size=8000', C.HERE + '/choose.ts', d, place], check=True, stdout=subprocess.DEVNULL)
C.W, C.H = 960, 600; keep = C.score; C.score = lambda *a, **k: {}; p = J['best'][0]; r = C.draft(d, place, base, [{k: p[k] for k in ('az', 'up', 'lens', 'high', 'sun', 'sky')}], 'pick-' + place)[0]; a, m = D.load(r['file']); pic = D.develop(a, D.Film(zone=.8, lens=p['lens'])); Image.fromarray(pic).save(o.replace('.png', '-alone.png'))
P.side(pic, Image.open(mine).convert('RGB'), o, f"CHOOSER: first of {J['tried']}, score {p['total']:.2f}", 'DIRECTOR', w=1200)
