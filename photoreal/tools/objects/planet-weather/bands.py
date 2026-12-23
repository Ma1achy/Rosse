"""python3 bands.py DIR OUT.png   the sheet of one storm by band: visible, near infrared (1.6, 1.25, .86 um as red, green, blue), 10.8 um as brightness temperature, radar as strongest echo, 10 GHz loss."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from develop import load, film
d, out = sys.argv[1:3]; W, H = 800, 500; s = Image.new('RGB', (5 * W // 2 * 2 // 2 * 1 + 0, 1)); rows = []
def ramp(x, stops): xs = [q[0] for q in stops]; return np.stack([np.interp(x, xs, [q[1][c] for q in stops]) for c in range(3)], -1).astype(np.uint8)
HEAT = [(205, (250, 250, 250)), (225, (200, 205, 215)), (250, (130, 135, 150)), (275, (70, 72, 82)), (300, (18, 18, 22))]
ECHO = [(-10, (12, 14, 18)), (5, (30, 60, 90)), (20, (40, 130, 150)), (35, (70, 170, 80)), (45, (225, 205, 70)), (52, (215, 95, 45)), (62, (190, 40, 90))]
font = ImageFont.load_default(20)
for n, t in (('low', 'from the ground, 9 km off'), ('orbit', 'from 130 km up')):
    a = []; 
    for b, l in (('visible', 'visible'), ('nir', 'near infrared 0.86 to 1.6 um: ice dark')): im, m = load(f'{d}/{n}-{b}.raw'); a.append((film(im, m, -1.0), f'{l}, {t}'))
    q, _ = load(f'{d}/{n}-sums.raw'); a.append((ramp(q[..., 0], HEAT), f'10.8 um: {q[...,0].min():.0f} to {q[...,0].max():.0f} K, cold is white')); a.append((ramp(q[..., 1], ECHO), f'radar: strongest echo, up to {q[...,1].max():.0f} dBZ')); a.append((ramp(q[..., 2], [(0, (10, 10, 12)), (1, (235, 235, 235))]), f'10 GHz: share let through, least {q[...,2].min():.2f}')); rows.append(a)
o = Image.new('RGB', (3 * W, 4 * H), (12, 12, 14)); dr = ImageDraw.Draw(o)
for r, a in enumerate(rows):
    for k, (p, l) in enumerate(a): x, y = (k % 3) * W, (2 * r + k // 3) * H; o.paste(Image.fromarray(p), (x, y)); dr.rectangle((x, y, x + 12 + dr.textlength(l, font), y + 30), fill=(0, 0, 0)); dr.text((x + 6, y + 4), l, (240, 240, 240), font)
o.save(out)
