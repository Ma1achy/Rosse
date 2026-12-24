"""sheets.py WHICH OUT_DIR: seeds (48 drawn, none picked), kin (designed ones, relatives, a mix, one with lent parts), kinds (all 58), bands (one view in three bands), through (looking through them). Every sheet says 'offline drawing'."""
import subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFont
import importlib.util as U
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); _s = U.spec_from_file_location('print_', H + '/../space-builders/develop.py'); sys.dont_write_bytecode = True; D = U.module_from_spec(_s); _s.loader.exec_module(D)
F = lambda s: ImageFont.load_default(size=s); B = os.environ.get('BIN', './target/release/instruments'); INK = (228, 226, 220)
def shot(f, args, ev=None):
    subprocess.run([B] + args[:1] + [f + '.f32'] + args[1:], check=True, stderr=subprocess.DEVNULL); D.show(D.read(f + '.f32'), f + '.png', [f'ev={ev}'] if ev is not None else []); return Image.open(f + '.png').convert('RGB')
def sheet(out, title, tiles, cols, w):
    a = [(n, i.resize((w, i.height * w // i.width), Image.LANCZOS)) for n, i in tiles]; h = max(i.height for _, i in a) + 34; s = Image.new('RGB', (w * cols, h * -(-len(a) // cols) + 70), (18, 18, 20)); d = ImageDraw.Draw(s); d.text((16, 16), title + '   offline drawing', font=F(28), fill=INK)
    for n, (t, i) in enumerate(a): x, y = n % cols * w, n // cols * h + 70; s.paste(i, (x, y)); d.text((x + 8, y + i.height + 5), t, font=F(18), fill=INK)
    s.save(out); print(out, s.size)
Q = 'w=480 h=320 spp=12 bounces=2 calm=2'.split(); os.makedirs('out/sh', exist_ok=True)
SPACE = set('weather-eye time-bearer word-bearer radar-plank flat-swarmer ringed-probe tube-eye cold-mirror sun-lens-eye three-lights orbit-wide-ear star-lens-fleet night-flower petal-shade silk-veils warm-map ice-strings sea-of-eyes'.split())
SIDE = {'mast-lens': 310, 'shade-scale': 255, 'great-lens': 290, 'ladder-mirror': 300, 'stone-conch': 330, 'ear-wall': 235, 'cold-mirror': 62, 'night-flower': 62, 'silk-veils': 62, 'hex-giant': 330, 'hex-ten': 330, 'eye-tank': 232, 'petal-shade': 350, 'sight-avenue': 215, 'sun-passage': 240}
which, dst = sys.argv[1], sys.argv[2]
def one(i, *more): a = [f'side={SIDE.get(i, 350 if i in SPACE else 250)}', f'up={40 if i == "petal-shade" else 9}'] if not any('side=' in m for m in more) else []; return shot(f'out/sh/{i}' + str(abs(hash(more)) % 9999 if more else ''), ['one', f'id={i}'] + a + Q + list(more), None)
if which == 'seeds':
    t = []
    for n in range(1, 49): t.append((f'seed {n}', shot(f'out/sh/s{n}', ['seed', f'n={n}', 'side=250' if n % 2 else 'side=300', 'up=10'] + Q)))
    sheet(dst + '/seeds.png', 'Seeds 1 to 48 in order, none picked: people, step, place and need are drawn, the shape is worked out.', t, 8, 480)
if which == 'kinds':
    ids = [r['id'] for r in json.load(open('records/index.json'))['records']]; sheet(dst + '/kinds.png', 'All 58 records.', [(i, one(i)) for i in ids], 8, 480)
if which == 'kin':
    t = []
    for i, w in (('gilt-bowl', 'whisper-bowl'), ('three-arm-array', 'great-ear'), ('pole-crown', 'storm-crown'), ('word-bearer', 'time-bearer')):
        t.append((i + ' (designed)', one(i))); t += [(f'relative {k}', one(i, f'kin={k}', 'side=250' if i not in SPACE else 'side=350', 'up=9')) for k in range(1, 9)]; t.append((f'mixed with {w}', one(i, f'with={w}', 'mix=0.5', 'side=250' if i not in SPACE else 'side=350', 'up=9')))
    sheet(dst + '/relatives.png', 'Four designed records, eight relatives of each, and one mix.', t, 10, 384)
if which == 'bands':
    k = {l.split('|')[0]: l.strip().split('|') for l in open('shots.txt') if l[0] != '#'}; t = []
    for n in ('valley', 'peak', 'conch'):
        for b, e, lab in (('vis', k[n][3].split('=')[1], 'visible'), ('near', str(float(k[n][3].split('=')[1]) + .2), 'near infrared: 1.65, .85, .64 um as red, green, blue'), ('thermal', '6.6', 'thermal: 12, 10.5, 8.5 um as red, green, blue')):
            t.append((f'{n}, {lab}', shot(f'out/sh/{n}-{b}', [k[n][1]] + k[n][2].split() + 'w=960 h=540 spp=10 bounces=2 calm=2'.split() + [f'band={b}'], e)))
    sheet(dst + '/bands.png', 'The same views in three bands.', t, 3, 960)
if which == 'through':
    f = {x['id']: x for x in json.load(open('out/through/facts.json'))}; t = [(f'{i}: {f[i]["areaM2"]:g} m2, {f[i]["seconds"]:g} s, {f[i]["skyElectrons"]:g} electrons of sky a pixel', Image.open(f'out/through/{i}.png').convert('RGB')) for i in f]; sheet(dst + '/through.png', 'Looking through what was found: one glowing cloud, 13 arc minutes wide, by the simulator of cloud/observe; only the instrument changes.', t, 4, 560)
