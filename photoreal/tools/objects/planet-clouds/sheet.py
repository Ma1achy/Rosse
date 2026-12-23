"""Pictures side by side for review: python3 sheet.py OUT.png COLUMNS WIDTH in.png ..."""
import sys
from PIL import Image
o, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; a = [x.resize((w, x.height * w // x.width), 1) for x in a]; rows = [a[i:i + n] for i in range(0, len(a), n)]; c = Image.new('RGB', (n * w, sum(max(x.height for x in r) for r in rows))); y = 0
for r in rows:
    for i, x in enumerate(r): c.paste(x, (i * w, y))
    y += max(x.height for x in r)
c.save(o)
