"""Picture sheets. python sheets.py <what> [quick]. Linear pictures are kept in out/linear as half-float .npz."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from light import *
import develop as V

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(s):
    try: return ImageFont.truetype(FONT, s)
    except OSError:
        import matplotlib; return ImageFont.truetype(os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data/fonts/ttf/DejaVuSans.ttf'), s)


def finish(name, img, pts, cam, mid=None, pct=82, local=0.38, latitude=0.84, share=0.035, sat=1.38, wb=(1.03, 1.0, 0.97), occult=1.0, text='', sub='', width=None, spikes=0.0, gain=1.0, keep=True, dist=None):
    """Glare, exposure, film. `occult` < 1 dims the direct star, as an occulting disc does; written on the picture."""
    a = splat(img.copy(), [(x, y, f * (occult if i == 0 else 1)) for i, (x, y, f) in enumerate(pts)])
    if keep: os.makedirs('out/linear', exist_ok=True); np.savez_compressed(f'out/linear/{name}.npz', img=(a / max(a.max(), 1e-30)).astype('f4'), scale=a.max())
    if isinstance(wb, str): v = np.maximum(a.reshape(-1, 3), 0); wb = (lambda q: q[1] / np.maximum(q, 1e-30))(np.percentile(v, 88, axis=0))
    a = a * np.array(wb); b = V.glare(a, share=share, spikes=spikes); m = mid or np.percentile(V.lum(b), pct); p = V.film(b, m / gain, local=local, sat=sat, latitude=latitude, radius=0.035)
    im = Image.fromarray((p * 255 + 0.5).astype('u1')); return label(im, text, sub, cam, dist)


def label(im, text, sub, cam=None, dist=None):
    d = ImageDraw.Draw(im); w, h = im.size; s = max(w // 64, 11); k = dict(stroke_width=1, stroke_fill=(0, 0, 0))
    if text: d.text((s, s * 0.8), text, (235, 235, 235), font(s), **k)
    if sub: d.text((s, s * 2.2), sub, (180, 180, 180), font(int(s * 0.75)), **k)
    if dist:
        au = dist * cam.pix; best = max([b for b in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000) if b / au < w * 0.25] or [1]); L = best / au
        d.line((w - s - L, h - s, w - s, h - s), (225, 225, 225), max(2, s // 8)); d.text((w - s - L, h - s * 2.2), f'{best} au', (225, 225, 225), font(int(s * 0.75)), **k)
    return im


def tile(ims, cols, gap=6):
    w, h = ims[0].size; n = (len(ims) + cols - 1) // cols; o = Image.new('RGB', (cols * w + (cols - 1) * gap, n * h + (n - 1) * gap), (18, 18, 18))
    for i, m in enumerate(ims): o.paste(m, ((i % cols) * (w + gap), (i // cols) * (h + gap)))
    return o


def save(im, name): os.makedirs('out', exist_ok=True); im.save(f'out/{name}'); print('wrote', name, im.size, flush=True)
