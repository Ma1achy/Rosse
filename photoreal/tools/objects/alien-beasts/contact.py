"""Contact sheet for judging: python3 contact.py out.png width a.png b.png ... two in a row."""
import sys, os
from PIL import Image
W = int(sys.argv[2]); a = [Image.open(p) for p in sys.argv[3:] if os.path.exists(p)]; a = [x.resize((W, int(x.height * W / x.width))) for x in a]; rows = [a[i:i + 2] for i in range(0, len(a), 2)]; w = Image.new('RGB', (2 * W, sum(max(x.height for x in r) for r in rows))); y = 0
for r in rows:
    for i, x in enumerate(r): w.paste(x, (i * W, y))
    y += max(x.height for x in r)
w.save(sys.argv[1])
