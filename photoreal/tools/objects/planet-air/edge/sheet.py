"""A contact sheet. python3 sheet.py OUT.png COLUMNS WIDTH picture ..."""
import sys; from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); f = sys.argv[4:]; h = w * 9 // 16; s = Image.new('RGB', (c * w, -(-len(f) // c) * h))
for i, p in enumerate(f): m = Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS); ImageDraw.Draw(m).text((6, 4), p.split('/')[-1][:-4], fill=(200, 200, 200)); s.paste(m, (i % c * w, i // c * h))
s.save(o)
