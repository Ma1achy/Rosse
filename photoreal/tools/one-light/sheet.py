"""Truth, today, choice, side by side, and the choice's error: sheet.py OUT WIDTH EXPOSURE truth plan choice"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from show import FONT, develop, read

out, w, ex = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
t, p, c = (read(f, w) for f in sys.argv[4:7])


def soft(v, n=4):
    h = v.shape[0] // n * n
    b = v[:h].reshape(h // n, n, w // n, n, 3).mean((1, 3)).mean(-1)
    return b


def error(m):
    """Blocks of 4 pixels: red too bright, blue too dark, full colour at 50 % of what is there."""
    a, b = soft(m), soft(t)
    e = np.clip((a - b) / (b + 0.05 * b.mean()) / 0.5, -1, 1)
    g = np.stack([np.maximum(e, 0), 0 * e, np.maximum(-e, 0)], -1)
    g = np.repeat(np.repeat(g, 4, 0), 4, 1)
    r = np.zeros_like(t)
    r[: g.shape[0]] = g
    return r


ims = []
for v, label in [(develop(t, ex), "TRUTH (path tracer)"), (develop(p, ex), "TODAY'S PLAN (cells, 4 numbers)"), (develop(c, ex), "CHOICE"),
                 (np.hstack([error(p)[:, ::2], error(c)[:, ::2]]), "ERROR: left plan, right choice; red bright, blue dark, full at 50 %")]:
    im = Image.fromarray((v.clip(0, 1) * 255 + 0.5).astype(np.uint8))
    f = ImageFont.truetype(FONT, 18)
    d = ImageDraw.Draw(im)
    b = d.textbbox((0, 0), label, font=f)
    d.rectangle((0, 0, b[2] + 16, b[3] + 10), fill=(0, 0, 0))
    d.text((8, 4), label, font=f, fill=(255, 255, 255))
    ims.append(im)
s = Image.new("RGB", (2 * w, 2 * ims[0].height))
for i, im in enumerate(ims):
    s.paste(im, (i % 2 * w, i // 2 * im.height))
s.save(out)
