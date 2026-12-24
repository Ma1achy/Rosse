"""pair.py OUT.png WIDTH COLS a.png b.png ... : several pictures on one sheet, for looking."""
import sys
from PIL import Image
o, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; I = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in I]; h = max(i.height for i in I); r = -(-len(I) // c); s = Image.new('RGB', (w * c, h * r))
for k, i in enumerate(I): s.paste(i, (k % c * w, k // c * h))
s.save(o)
