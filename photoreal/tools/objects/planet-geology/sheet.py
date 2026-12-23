"""Puts pictures side by side for looking at: sheet.py OUT COLUMNS WIDTH name ..."""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = [Image.open(f'out/{n}.ppm') for n in sys.argv[4:]]
ims = [i.resize((w, i.height * w // i.width), Image.LANCZOS) if i.width != w else i for i in ims]; h = max(i.height for i in ims)
s = Image.new('RGB', (w * c, h * -(-len(ims) // c)))
for k, i in enumerate(ims): s.paste(i, (k % c * w, k // c * h))
s.save(o)
