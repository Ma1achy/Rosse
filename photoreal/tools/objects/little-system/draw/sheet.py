"""sheet.py DIR OUT.png COLS EV [names...]: many small pictures side by side, developed alike."""
import sys, os
from prints import show, read, font
from PIL import Image, ImageDraw
d, out, cols, ev = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; names = sys.argv[5:]; EV = dict(crisp=1.6, crumb=2.0, nearly=1.5, elbow=1.9, also=2.0, lump=1.7, regret=2.2, further=1.4, here=.9, bath=1.0, slip=.4, enough=.2, goodness=.7, second=.8, ouch=.9, pip=.6)  # each exposed for itself, in stops
ims = [show(read(f'{d}/{n}.f32'), [f'ev={EV.get(n, 1) + float(ev)}', 'label=0'])[0] for n in names]; w, h = ims[0].size; rows = -(-len(ims) // cols); s = Image.new('RGB', (w * cols, h * rows)); q = ImageDraw.Draw(s)
for i, (n, im) in enumerate(zip(names, ims)): s.paste(im, (i % cols * w, i // cols * h)); q.text((i % cols * w + 10, i // cols * h + 8), dict(second='Second Go').get(n, n.capitalize()), fill=(210, 210, 205), font=font(max(12, w // 24)))
t = 'offline drawing'; F = font(22); q.text((s.width - q.textlength(t, F) - 20, s.height - 40), t, fill=(200, 200, 195), font=F); s.save(out)
