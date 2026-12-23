# Plan maps by group with a scale bar: node draw.ts <names> --map first, then python3 catalogue.py out_dir. Needs Pillow.
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
GROUPS = {'rivers': ['meander', 'braid', 'delta', 'fan', 'canyon', 'incised', 'terraces', 'falls', 'badlands', 'scabland'], 'coasts-limestone': ['coast', 'lagoon', 'atoll', 'barrier', 'karst', 'travertine'], 'ice': ['glacier', 'snout', 'fjord', 'calving', 'shelf', 'till', 'frozen', 'joined'], 'other-worlds': ['titan', 'marspits', 'marspolar', 'pluto']}
def nice(m):
    for v in [1, 2, 5, 10, 20, 50, 100, 200, 500, 1e3, 2e3, 5e3, 1e4, 2e4, 5e4]:
        if v > m * 0.16: return v
f = ImageFont.load_default(26); W = 640
for g, names in GROUPS.items():
    c = 4 if len(names) > 6 else 3 if len(names) > 4 else 2; rows = -(-len(names) // c); s = Image.new('RGB', (W * c, (W + 44) * rows), (22, 22, 24)); d = ImageDraw.Draw(s)
    for k, n in enumerate(names):
        m = json.load(open(f'{here}/.cache/{n}.json'))['r']; size = m['n'] * m['dx']; x, y = k % c * W, k // c * (W + 44); s.paste(Image.open(f'{here}/out/{n}-plan.png').convert('RGB').resize((W - 8, W - 8), Image.LANCZOS), (x + 4, y + 4)); b = nice(size); px = b / size * (W - 8)
        d.text((x + 10, y + W + 2), n, font=f, fill=(235, 235, 235)); d.rectangle((x + W - 14 - px, y + W + 26, x + W - 14, y + W + 32), fill=(235, 235, 235)); d.text((x + W - 24 - px, y + W + 2), f'{b/1000:g} km' if b >= 1000 else f'{b} m', font=f, fill=(235, 235, 235), anchor='ra')
    s.save(f'{out}/catalogue-{g}.png')
