"""Puts pictures side by side for judging: python3 pair.py out.png a.png b.png ..."""
import sys
from PIL import Image
a = [Image.open(p) for p in sys.argv[2:]]; w = Image.new('RGB', (sum(x.width for x in a), max(x.height for x in a))); q = 0
for x in a: w.paste(x, (q, 0)); q += x.width
w.save(sys.argv[1])
