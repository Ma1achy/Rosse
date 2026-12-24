"""caption.py IN.png OUT.png "words": writes 'offline drawing' and a line of words into the lower left corner."""
import sys; from PIL import Image, ImageDraw, ImageFont
a = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(a); s = a.width / 1920; f = ImageFont.load_default(size=int(21 * s)); t = 'offline drawing' + (' | ' + sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else ''); x, y = 26 * s, a.height - 42 * s
for o in [(1, 1), (-1, 1), (1, -1), (-1, -1)]: d.text((x + o[0] * 1.4 * s, y + o[1] * 1.4 * s), t, fill=(0, 0, 0), font=f)
d.text((x, y), t, fill=(236, 236, 230), font=f); a.save(sys.argv[2])
