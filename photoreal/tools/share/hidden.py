"""How the hidden mark of cloud/picture-codes fares under every service profile. It uses that job's own marker and reader.
   python3 tools/share/hidden.py folder-of-pictures checkout-of-picture-codes work-folder [--sizes 1600,1280] [--formats png,jpeg95] [--only a,b] [--profiles x,y]"""
import argparse, collections, io, json, os, queue, struct, subprocess, threading, time
from PIL import Image
from harm import PROFILES, harm
a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('codes'); a.add_argument('work')
a.add_argument('--sizes', default='1600'); a.add_argument('--formats', default='png'); a.add_argument('--only'); a.add_argument('--profiles'); a.add_argument('--strength', type=float, default=1); a.add_argument('--jobs', type=int, default=os.cpu_count())
o = a.parse_args(); os.makedirs(o.work, exist_ok=True)
NODE = ['node', '--experimental-strip-types', '--no-warnings', os.path.join(o.codes, 'tools/picture-codes/node.ts')]
pics = o.only.split(',') if o.only else sorted(f[:-4] for f in os.listdir(o.src) if f.endswith('.png'))
todo = []
for i, f in enumerate(pics):
    for size in map(int, o.sizes.split(',')):
        img = Image.open(os.path.join(o.src, f + '.png')).convert('RGB')
        if max(img.size) > size: k = size / max(img.size); img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
        plain, marked = (os.path.abspath(os.path.join(o.work, f'{f}-{size}{t}.png')) for t in ('', '-m')); img.save(plain); todo.append([plain, marked, i + 1, o.strength])
said = {r[0]: r for r in json.loads(subprocess.run(NODE + ['mark'], input=json.dumps(todo), capture_output=True, text=True, check=True).stdout)}
jobs, rows = queue.Queue(), []
for (plain, marked, *_), (f, size) in zip(todo, [(f, s) for f in pics for s in o.sizes.split(',')]):
    for fmt in o.formats.split(','):
        for p in (o.profiles.split(',') if o.profiles else PROFILES): jobs.put((marked, f, size, fmt, p))
def worker():
    n = subprocess.Popen(NODE + ['serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    while True:
        try: marked, f, size, fmt, p = jobs.get_nowait()
        except queue.Empty: n.stdin.close(); n.wait(); return
        img = Image.open(marked).convert('RGB')
        if fmt.startswith('jpeg'): b = io.BytesIO(); img.save(b, 'JPEG', quality=int(fmt[4:]), subsampling=0); img = Image.open(b).convert('RGB')
        img, _ = harm(img, PROFILES[p]); img = img.convert('RGBA')
        n.stdin.write(struct.pack('<II', *img.size) + img.tobytes()); n.stdin.flush(); r = json.loads(n.stdout.readline()); _, _, core, view, edits = said[marked]
        got = 'none' if not r['core'] else 'wrong' if r['core'] != core or r['view'] not in (None, view) or r['edits'] not in (None, edits) else 'whole' if r['view'] and r['edits'] else 'place'
        rows.append(dict(picture=f, size=size, format=fmt, profile=p, got=got, ms=r['ms']))
t0 = time.time(); ts = [threading.Thread(target=worker) for _ in range(o.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
json.dump(rows, open(os.path.join(o.work, 'rows.json'), 'w'))
c = collections.defaultdict(collections.Counter)
for r in rows: c[(r['profile'], r['size'], r['format'])][r['got']] += 1
print(f'{len(rows)} readings in {time.time() - t0:.0f} s; wrong places: {sum(r["got"] == "wrong" for r in rows)}; marking {max(r[1] for r in said.values()):.0f} ms at most')
print('| Service | export | wholly found | place only | nothing | wrong |\n|---|---|---|---|---|---|')
for (p, s, f), v in c.items(): print(f'| {p} | {s} {f} | {v["whole"]} | {v["place"]} | {v["none"]} | {v["wrong"]} |')
for f in pics: print(f, sum(r['picture'] == f and r['got'] in ('whole', 'place') for r in rows), 'of', sum(r['picture'] == f for r in rows))
