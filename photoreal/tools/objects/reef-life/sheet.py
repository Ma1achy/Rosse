"""Joins pictures: python3 sheet.py out.png columns a.png b.png ... ; each is shown at the first one's size."""
import sys; from PIL import Image
f = [Image.open(p).convert('RGB') for p in sys.argv[3:]]; n = int(sys.argv[2]); w, h = f[0].size; o = Image.new('RGB', (n * w, -(-len(f) // n) * h))
for i, p in enumerate(f): o.paste(p.resize((w, h), Image.LANCZOS) if p.size != (w, h) else p, (i % n * w, i // n * h))
o.save(sys.argv[1])
