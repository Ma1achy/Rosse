"""One view in three bands, side by side with what each shows: python3 bands.py OUT visible.raw near.raw thermal.raw. Near infrared: 1030, 860, 750 nm shown as red, green, blue. Thermal: kelvin at 10 um as grey, from cold (dark) to warm."""
import sys, numpy as np, film as F
from PIL import Image, ImageDraw
def kelvin(p): im, _ = F.D.load(p); return 1438.78 / np.log(1 + 6 * (np.exp(1438.78 / 300) - 1) / np.maximum(im[..., 1], 1e-3))
if __name__ == '__main__':
    v = [F.develop(sys.argv[2])[0], F.develop(sys.argv[3])[0]]; T = kelvin(sys.argv[4]); lo, hi = np.percentile(T, [1.5, 99.5]); v.append(np.repeat((np.clip((T - lo) / (hi - lo), 0, 1)**.9 * 255)[..., None], 3, -1).astype(np.uint8))
    s = Image.fromarray(np.vstack(v)); d = ImageDraw.Draw(s); h = v[0].shape[0]
    for i, t in enumerate(('visible', 'near infrared: 1030, 860, 750 nm as red, green, blue (rock and soil extrapolated)', f'thermal, 10 um: {lo - 273.15:.0f} C dark to {hi - 273.15:.0f} C bright')): d.text((14, i * h + 10), t, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0), font_size=max(12, h // 38))
    s.save(sys.argv[1]); print('thermal range', lo - 273.15, hi - 273.15, 'C')
