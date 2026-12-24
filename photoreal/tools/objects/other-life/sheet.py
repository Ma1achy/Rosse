"""Pictures side by side. python3 sheet.py OUT.png COLUMNS WIDTH in.png[:label] ..."""
import sys
from PIL import Image, ImageDraw
out, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [(x.split(':') + [''])[:2] for x in sys.argv[4:]]; I = [Image.open(p).convert('RGB') for p, _ in L]; cw = w // n; ch = round(cw * I[0].height / I[0].width); S = Image.new('RGB', (cw * n, ch * -(-len(I) // n))); d = ImageDraw.Draw(S)
for i, im in enumerate(I):
    x, y = i % n * cw, i // n * ch; S.paste(im.resize((cw, ch), Image.LANCZOS), (x, y))
    if L[i][1]: d.text((x + 6, y + 4), L[i][1], fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0), font_size=max(11, cw // 28))
S.save(out)
