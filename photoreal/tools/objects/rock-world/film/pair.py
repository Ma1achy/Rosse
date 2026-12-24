"""Pictures under each other, or in a grid: pair.py OUT COLS IN..."""
import sys
from PIL import Image
o, c, f = sys.argv[1], int(sys.argv[2]), [Image.open(x).convert('RGB') for x in sys.argv[3:]]; w, h = max(i.width for i in f), max(i.height for i in f); r = (len(f) + c - 1) // c; s = Image.new('RGB', (w * c, h * r))
for i, x in enumerate(f): s.paste(x, (w * (i % c), h * (i // c)))
s.save(o)
