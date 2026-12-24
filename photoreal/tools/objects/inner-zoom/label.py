"""Size bar, instrument and field on every picture, from the numbers that made it."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
UNITS = [(1e-3, 'mm'), (1e-6, 'µm'), (1e-9, 'nm'), (1e-12, 'pm'), (1e-15, 'fm'), (1e-18, 'am')]
def size(m):
    for u, n in UNITS:
        if m >= u * .999: return f'{m / u:.3g} {n}'
    return f'{m:.2g} m'
def nice(m): k = 10 ** math.floor(math.log10(m)); q = m / k; return (5 if q >= 5 else 2 if q >= 2 else 1) * k
def label(a, field, tool, what='', scale=None):
    """a: float 0..1 picture; field: metres across; tool: the instrument in plain words; what: one line."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGB'); W, H = im.size; s = scale or max(13, W // 42); d = ImageDraw.Draw(im, 'RGBA'); f, g = ImageFont.truetype(FONT, s), ImageFont.truetype(FONT, int(s * .82)); h = int(s * (2.75 if what else 1.75)); d.rectangle([0, H - h, W, H], fill=(8, 9, 11, 205)); y = H - h + s * .32
    b = nice(field * .24); w = b / field * W; x = W - s * .8 - w; d.rectangle([x, y + s * 1.12, x + w, y + s * 1.12 + max(2, s // 6)], fill=(255, 255, 255, 255)); t = size(b); d.text((x + w / 2 - d.textlength(t, font=g) / 2, y - s * .1), t, font=g, fill=(255, 255, 255)); d.text((s * .7, y - s * .08), tool, font=f, fill=(255, 255, 255))
    n = int(s * .82)
    while what and n > 8 and d.textlength(what, font=g) > x - s * 1.7: n -= 1; g = ImageFont.truetype(FONT, n)          # never into the size bar
    if what: d.text((s * .7, y + s * 1.18), what, font=g, fill=(196, 202, 210))
    return im
def names(im, marks, field):
    """Letters beside atoms of a drawn view. marks: (x, y, text), same unit as field, from the middle of the picture."""
    W, H = im.size; d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, max(11, W // 40))
    for x, y, t in marks: X, Y = W / 2 + x / field * W + W * .016, H / 2 - y / field * W - W * .036; d.text((X, Y), t, font=f, fill=(255, 214, 140), stroke_width=2, stroke_fill=(8, 10, 16))
    return im
def grid(ims, n, gap=10):
    w, h = ims[0].size; r = math.ceil(len(ims) / n); out = Image.new('RGB', (n * w + (n + 1) * gap, r * h + (r + 1) * gap), (14, 15, 17))
    for i, m in enumerate(ims): out.paste(m, (gap + i % n * (w + gap), gap + i // n * (h + gap)))
    return out
