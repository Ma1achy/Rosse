"""Two pictures of one view with their names on them, old on the left: python3 pair.py OUT LEFT.png RIGHT.png "left words" "right words" [width of each]"""
import sys
from PIL import Image, ImageDraw
o, a, b, s, t = sys.argv[1:6]; w = int(sys.argv[6]) if len(sys.argv) > 6 else 1000; p = [Image.open(x).convert('RGB') for x in (a, b)]; p = [x.resize((w, x.height * w // x.width), Image.LANCZOS) for x in p]; r = Image.new('RGB', (2 * w + 6, p[0].height), (255, 255, 255))
for i, (x, k) in enumerate(zip(p, (s, t))): ImageDraw.Draw(x).text((16, 12), k, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), font_size=max(16, w // 38)); r.paste(x, (i * (w + 6), 0))
r.save(o)
