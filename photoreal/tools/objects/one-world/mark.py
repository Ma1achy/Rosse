"""mark.py BASE nebula|home OUT.png: the developed picture with a thin ring round the target nebula, or round the home star."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
b, what, out = sys.argv[1:4]; d = json.load(open(b + '.discs.json')); im = Image.open(b + '.png').convert('RGB'); w, h = im.size; k = np.tan(d['fov'] / 2) / (h / 2)
q = d['target'] if what == 'nebula' else next(x for x in d['discs'] if x['what'] == 'star'); v = np.array(q['dir']); z = v @ np.array(d['fwd'])
x, y = v @ np.array(d['right']) / z / k + w / 2, h / 2 - v @ np.array(d['up']) / z / k
R = 60 / q['pc'] / k if what == 'nebula' else 14 * w / 1600; g = ImageDraw.Draw(im); f = ImageFont.load_default(max(11, w // 72))
g.ellipse((x - R, y - R, x + R, y + R), outline=(255, 235, 190), width=max(1, w // 900)); t = f"region 284, {q['pc']:.0f} pc" if what == 'nebula' else 'the home star'
g.text((min(x + R * .75 + 6, w - 9 * w // 72), y - R * .75 - w // 60), t, fill=(255, 235, 190), font=f); im.save(out); print(round(x), round(y))
