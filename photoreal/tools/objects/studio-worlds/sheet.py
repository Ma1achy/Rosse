"""Contact sheet with names. python3 sheet.py out.png "title" columns width name=file ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, title, cols, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); it = [a.split('=', 1) for a in sys.argv[5:]]
import glob; f = next(iter(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)), None); F = lambda s: ImageFont.truetype(f, s) if f else ImageFont.load_default(s)
ims = [(n, Image.open(p).convert('RGB')) for n, p in it]; h = round(w * ims[0][1].height / ims[0][1].width); s = max(13, w // 30); rows = -(-len(ims) // cols); o = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + s + 14) + 2 * s + 16), (24, 24, 26)); d = ImageDraw.Draw(o); d.text((10, 8), title, font=F(int(s * 1.2)), fill=(230, 230, 230))
for i, (n, im) in enumerate(ims): x, y = 8 + i % cols * (w + 8), 2 * s + 12 + i // cols * (h + s + 14); o.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 2, y + h + 2), n, font=F(s), fill=(210, 210, 210))
o.save(out)
