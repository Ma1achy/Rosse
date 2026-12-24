"""sheet.py OUT.png WIDTH COLUMNS NAME...: lays pictures of out/ side by side."""
import sys
from PIL import Image
o, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
f = [Image.open(f'out/{n}.png') for n in sys.argv[4:]]
h = w * f[0].height // f[0].width
s = Image.new('RGB', (w * c, h * ((len(f) + c - 1) // c)))
for i, x in enumerate(f): s.paste(x.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
s.save(o)
