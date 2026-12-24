"""Pictures side by side, two across: python3 tile.py OUT.png a.png b.png ..."""
import sys
from PIL import Image
I = [Image.open(p).convert('RGB') for p in sys.argv[2:]]; w, h = I[0].size; S = Image.new('RGB', (2 * w + 6, -(-len(I) // 2) * (h + 6)), (255, 255, 255))
for k, i in enumerate(I): S.paste(i.resize((w, h)), (k % 2 * (w + 6), k // 2 * (h + 6)))
S.save(sys.argv[1])
