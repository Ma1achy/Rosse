"""Linear frames of render.cpp to pictures. python develop.py FRAME.f32 W H OUT.png lines|visible [EXPOSURE] [BIN]
Exposure, telescope glare from the true brightness, then a film curve that rolls off to white; no survey stretch.
lines: [S II] red, H-alpha green, [O III] blue. visible: starlight plus all lines in their own colours."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../variety'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from develop import line
def glare(a):
    h, w = a.shape[:2]; o = .86 * a
    for q, s in ((.08, .0012), (.035, .005), (.017, .018), (.008, .06)):
        k = max(1, int(s * h / 4)); H, W = h // k * k, w // k * k; b = a[:H, :W].reshape(H // k, k, W // k, k, 3).mean((1, 3)); g = np.stack([gaussian_filter(b[..., c], max(.4, s * h / k), mode='nearest') for c in range(3)], -1)
        if k > 1: g = np.stack([np.asarray(Image.fromarray(g[..., c].astype('f4')).resize((w, h), Image.BICUBIC)) for c in range(3)], -1)
        o = o + q * g
    return np.maximum(o, 0)
def film(x):
    x = np.maximum(x, 0) @ (np.eye(3) * .91 + .03); y = 1 - np.exp(-1.25 * x ** 1.08); return np.where(y < .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)
def colours(f, kind):
    if kind == 'lines': return np.stack([1.5 * f[..., 3] + .12 * f[..., 0], .72 * f[..., 0], .75 * f[..., 1]], -1)
    # Lsun to 1e36 erg/s: 3.83e33; a band of about 90 nm in each layer holds an eighth of a star's light [A].
    stars = f[..., 4:7] * 3.83e33 / 1e36 / 8
    return stars + f[..., :1] * (line(656) + .3 * line(486)) + f[..., 1:2] * line(501) + f[..., 2:3] * line(656) + f[..., 3:4] * line(672)
def develop(a, exposure): return (np.clip(film(glare(a * exposure)), 0, 1) * 255 + .5).astype('u1')
def frame(p, W, H, b=1):
    f = np.fromfile(p, 'f4').reshape(H, W, 7); return f.reshape(H // b, b, W // b, b, 7).mean((1, 3)) if b > 1 else f
def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default(n)
def bar(im, px_pc, pc, text):
    d = ImageDraw.Draw(im); n = int(pc / px_pc); x, y = 40, im.height - 50; d.rectangle((x, y, x + n, y + 4), fill=(235, 235, 235)); d.text((x, y - 30), f"{pc / 1000:g} kpc" if pc >= 1000 else f'{pc:g} pc', fill=(235, 235, 235), font=font(20)); d.text((40, 28), text, fill=(235, 235, 235), font=font(22)); return im
if __name__ == '__main__':
    p, W, H, out, kind = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; b = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    a = colours(frame(p, W, H, b), kind); e = float(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != 'auto' else (.5 / np.percentile(a.mean(-1), 98.9) if kind == 'lines' else .42 / np.percentile(a.mean(-1), 85))
    im = Image.fromarray(develop(a, e)); print(out, 'exposure', f'{e:.3g}')
    if len(sys.argv) > 10: bar(im, float(sys.argv[8]) * b, float(sys.argv[9]), sys.argv[10])
    im.save(out)
