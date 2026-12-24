"""Prints every design on real pictures, harms them with every profile and reads them back.
   python3 tools/share/designs.py folder-of-pictures work-folder [--sheet]"""
import collections, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from harm import PROFILES, harm
HERE = os.path.dirname(os.path.abspath(__file__)); src, work = sys.argv[1:3]; os.makedirs(work, exist_ok=True)
DESIGNS = ['edge', 'edge-white', 'wide', 'stamp', 'plate', 'corner', 'lcd', 'qr']
NAMES = ['Lantern Reach', 'Ossel', "Vantry's Rest", 'Quiet Water', 'The Long Shallows', 'Merrow Gap', 'Isk', 'Tallow Fields', 'Hollin Deep', 'Bright Harrow', 'Senna Minor', 'Orrin Wall', 'Cold Lamp', 'Tessaly']
def ask(name, jobs):
    f = os.path.join(work, name + '.json'); json.dump(jobs, open(f, 'w'))
    return json.loads(subprocess.check_output(['npx', 'vite-node', 'tools/share/print-dump.ts', f], cwd=os.path.join(HERE, '../..')).splitlines()[-1])
make, pics = [], sorted(f for f in os.listdir(src) if f.endswith('.png'))
for i, f in enumerate(pics):
    img = Image.open(os.path.join(src, f)).convert('RGBA'); raw = os.path.abspath(os.path.join(work, f + '.rgba')); open(raw, 'wb').write(img.tobytes())
    for d in DESIGNS: make.append(dict([('in', raw)], w=img.width, h=img.height, design=d, name=NAMES[i % 14], scene=[0, 14, 15, 2][i % 4], out=os.path.abspath(os.path.join(work, f'{f[:-4]}-{d}.rgba'))))
sizes = ask('make', dict(make=make))['made']
for m, s in zip(make, sizes): Image.frombytes('RGBA', s, open(m['out'], 'rb').read()).convert('RGB').save(m['out'][:-5] + '.png')
def one(job):
    k, (m, s) = job; out = []
    img = Image.open(m['out'][:-5] + '.png')
    for p in PROFILES.values():
        h, _ = harm(img, p); path = f"{m['out'][:-5]}~{p['id']}.rgba"; open(path, 'wb').write(h.convert('RGBA').tobytes())
        out.append(dict([('in', path)], w=h.width, h=h.height, scene=m['scene'], tag=[m['design'], p['id']]))
    got = ask(f'read{k}', dict(read=out))['read']
    for o in out: os.remove(o['in'])
    return [(o['tag'], g) for o, g in zip(out, got)]
with ThreadPoolExecutor(os.cpu_count()) as pool: rows = [r for part in pool.map(one, enumerate(zip(make, sizes))) for r in part]
table = collections.defaultdict(collections.Counter); ms = sorted(g['ms'] for _, g in rows)
for (d, p), g in rows: table[(d, p)][g['got']] += 1
print(f'{len(pics)} pictures; {len(rows)} readings; wrong places: {sum(g["got"] == "WRONG" for _, g in rows)}; reading time median {ms[len(ms) // 2]} ms, worst {ms[-1]} ms')
print('| Service | ' + ' | '.join(DESIGNS) + ' |\n|---' * 1 + '|---' * len(DESIGNS) + '|')
for p in PROFILES: print(f'| {p} | ' + ' | '.join(f"{table[(d, p)]['right']}" for d in DESIGNS) + ' |')
try:                                              # what a phone's camera app would do, by an independent decoder (test tool only)
    import zxingcpp
    seen = collections.Counter()
    for m in make:
        if m['design'] == 'qr':
            img = Image.open(m['out'][:-5] + '.png')
            for p in PROFILES.values(): seen[p['id']] += any('#C' in b.text for b in zxingcpp.read_barcodes(harm(img, p)[0].convert('RGB')))
    print('QR design read by zxing-cpp:', dict(seen))
except ImportError: print('zxing-cpp is not here: the QR design was read by our own reader only')
json.dump([[*t, g] for t, g in rows], open(os.path.join(work, 'result.json'), 'w'))
