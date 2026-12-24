"""The same view in light the eye sees, near infrared and heat, side by side.   python3 bands.py IN.f32 OUT.png [ev] [star K]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
from develop import develop, load, code
def heat(src):
    t = load(src)[..., 4]; w = t[t > 150]; lo, hi = np.percentile(w, (1, 99.5)); hi = max(hi, lo + 4); x = np.clip((t - lo) / (hi - lo), 0, 1); return (code(np.stack([x ** 1.4 * .92 + (t > 150) * .012] * 3, -1)) * 255 + .5).astype('u1'), f'Heat of the ground: black {lo - 273:.0f} C, white {hi - 273:.0f} C'
def main(src, out, ev=.3, star=5772.):
    f = ImageFont.truetype(matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans.ttf', 24); W, H = 1200, 675
    s = Image.new('RGB', (3 * W + 40, H + 64), (18, 19, 21)); d = ImageDraw.Draw(s)
    for i, (m, t) in enumerate((('eye', 'Visible: 610, 550, 465 nm as red, green, blue'), ('nir', 'Near infrared: 850, 610, 550 nm as red, green, blue'), ('heat', ''))):
        px, t = heat(src) if m == 'heat' else (develop(src, ev, m, star), t); a = Image.fromarray(px); a = a.resize((W, W * a.height // a.width), Image.LANCZOS); s.paste(a, (i * (W + 20), 64)); d.text((i * (W + 20) + 12, 18), t, font=f, fill=(226, 228, 232))
    s.save(out)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else .3, float(sys.argv[4]) if len(sys.argv) > 4 else 5772.)
