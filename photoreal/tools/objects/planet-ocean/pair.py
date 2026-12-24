"""pair.py OLD.png NEW.png OUT.png [note]: OLD left, NEW right, from the same place, labelled."""
import sys
from PIL import Image, ImageDraw, ImageFont
a, b = (Image.open(p).convert('RGB') for p in sys.argv[1:3]); w, h = a.size; b = b.resize((w, h)); o = Image.new('RGB', (2 * w + 12, h + 64), (18, 18, 18)); o.paste(a, (0, 64)); o.paste(b, (w + 12, 64)); d = ImageDraw.Draw(o); f = ImageFont.load_default(34); note = sys.argv[4] if len(sys.argv) > 4 else ''
d.text((16, 12), 'OLD' + (': ' + note if note else ''), font=f, fill=(235, 235, 235)); d.text((w + 28, 12), 'NEW', font=f, fill=(235, 235, 235)); o.save(sys.argv[3])
