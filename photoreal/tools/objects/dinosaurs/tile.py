"""tile.py OUT WIDTH COLS FILE...: pictures side by side."""
import sys; from PIL import Image
o, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f).convert('RGB') for f in sys.argv[4:]]; I = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in I]
rows = [I[k:k + c] for k in range(0, len(I), c)]; H = [max(i.height for i in r) for r in rows]; S = Image.new('RGB', (w * c, sum(H)), 'white'); y = 0
for r, h in zip(rows, H):
    for k, i in enumerate(r): S.paste(i, (k * w, y))
    y += h
S.save(o)
