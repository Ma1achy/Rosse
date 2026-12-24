"""Pictures side by side: python3 sheet.py out.png columns width a.png b.png ..."""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); im = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; im = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in im]; h = max(i.height for i in im); r = -(-len(im) // c); S = Image.new('RGB', (c * w + 6 * (c - 1), r * h + 6 * (r - 1)), (20, 20, 20))
for k, i in enumerate(im): S.paste(i, (k % c * (w + 6), k // c * (h + 6)))
S.save(o)
