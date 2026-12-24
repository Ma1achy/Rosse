"""Joins pictures into one sheet for looking.   python3 tile.py OUT columns in.png..."""
import sys
from PIL import Image
o, c, f = sys.argv[1], int(sys.argv[2]), [Image.open(x).convert('RGB') for x in sys.argv[3:]]; w, h = f[0].size; r = -(-len(f) // c); s = Image.new('RGB', (w * c, h * r))
for i, x in enumerate(f): s.paste(x, (w * (i % c), h * (i // c)))
s.save(o)
