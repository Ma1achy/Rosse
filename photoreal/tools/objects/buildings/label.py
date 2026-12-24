"""label.py in.png out.png view.json|text...: names under the things of a sheet, or one line of words at the top left."""
import sys, json, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
def font(s):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        try: return ImageFont.truetype(f, s)
        except OSError: pass
    return ImageFont.load_default(s)
def cam(view):
    k = {l.split()[0]: [float(x) for x in l.split()[1:]] for l in open(view) if l.strip()}; e = np.array(k['eye']); f = np.array(k['look']) - e; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); w, h = k['size']; t = np.tan(np.radians(k['fov'][0]) / 2)
    return lambda p: ((np.dot(p - e, r) / np.dot(p - e, f) / t + 1) * w / 2, h / 2 - np.dot(p - e, u) / np.dot(p - e, f) / t * w / 2)
if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(im)
    if sys.argv[3].endswith('.json'):
        c = cam(sys.argv[3].replace('.json', '.view')); F = font(round(im.width / 105))
        for q in json.load(open(sys.argv[3])): x, y = c(np.array([q['x'] + q['w'] / 2, q['y'] - q.get('off', 5), 0])); d.text((x, y), q['name'], fill=(25, 25, 25) if q.get('dark', 1) else (250, 250, 250), font=F, anchor='mm', align='center')
    else: F = font(round(im.width / 70)); d.text((im.width * .012, im.width * .010), ' '.join(sys.argv[3:]), fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(sys.argv[2])
