"""python3 sheet.py out.png columns width a.png b.png ...   pictures side by side for looking at."""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); im = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; h = max(int(i.height * w / i.width) for i in im); S = Image.new('RGB', (c * w, -(-len(im) // c) * h))
for n, i in enumerate(im): S.paste(i.resize((w, int(i.height * w / i.width)), Image.LANCZOS), (n % c * w, n // c * h))
S.save(o)
