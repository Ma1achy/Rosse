"""A sheet of small pictures with names. python3 roundsheet.py OUT.png cols width IN.png..."""
import sys
from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); im = [(p.split('/')[-1].rsplit('.', 1)[0], Image.open(p).convert('RGB')) for p in sys.argv[4:]]; im = [(n, i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)) for n, i in im]
h = max(i.height for _, i in im); S = Image.new('RGB', (c * w, -(-len(im) // c) * (h + 16)), (20, 20, 20)); d = ImageDraw.Draw(S)
for k, (n, i) in enumerate(im): S.paste(i, (k % c * w, k // c * (h + 16) + 16)); d.text((k % c * w + 4, k // c * (h + 16) + 2), n, fill=(230, 230, 160))
S.save(o)
