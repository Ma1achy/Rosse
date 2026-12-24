"""How small and how hard pressed a print may be: python3 tools/share/limits.py folder-made-by-designs.py [designs]"""
import json, os, subprocess, sys
from PIL import Image
from harm import harm
HERE = os.path.dirname(os.path.abspath(__file__)); work = sys.argv[1]; designs = sys.argv[2].split(',') if len(sys.argv) > 2 else ['edge', 'edge-white', 'wide', 'qr']
make = [m for m in json.load(open(os.path.join(work, 'make.json')))['make'] if m['design'] in designs]; cases = [(n, q) for n in (640, 480, 400, 320, 240) for q in (75, 40)]; jobs = []
for m in make:
    img = Image.open(m['out'][:-5] + '.png')
    for n, q in cases:
        h, _ = harm(img, dict(steps=[dict(longest=n, format='jpeg', quality=q, chroma='4:2:0')])); path = f"{m['out'][:-5]}~{n}-{q}.rgba"; open(path, 'wb').write(h.convert('RGBA').tobytes()); jobs.append(dict([('in', path)], w=h.width, h=h.height, scene=m['scene'], tag=(m['design'], n, q)))
f = os.path.join(work, 'limits.json'); json.dump(dict(read=jobs), open(f, 'w'))
got = json.loads(subprocess.check_output(['npx', 'vite-node', 'tools/share/print-dump.ts', f], cwd=os.path.join(HERE, '../..')).splitlines()[-1])['read']
for j in jobs: os.remove(j['in'])
print('| Longest side, quality | ' + ' | '.join(designs) + ' |\n|---' + '|---' * len(designs) + '|')
for n, q in cases: print(f'| {n}, {q} | ' + ' | '.join(str(sum(g['got'] == 'right' for j, g in zip(jobs, got) if j['tag'] == (d, n, q))) for d in designs) + ' |')
print('of', len(make) // len(designs), 'pictures; wrong places:', sum(g['got'] == 'WRONG' for g in got))
