"""Pictures from linear light. show.py OUT.png WIDTH EXPOSURE file[:label] ... [cols=2]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def develop(v, exposure):
    """One curve for all, highlights rolled off, hue of bright things kept in part. No lift, no tint."""
    v = np.maximum(v, 0) * exposure
    m = v.max(-1, keepdims=True)
    s = 1 - np.exp(-m)
    per = 1 - np.exp(-v)
    c = 0.6 * v * (s / np.maximum(m, 1e-9)) + 0.4 * per
    return np.where(c < 0.0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def read(path, w):
    v = np.fromfile(path, np.float32)
    return v.reshape(-1, w, 3)


if __name__ == "__main__":
    out, w, ex = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    rest = [a for a in sys.argv[4:] if not a.startswith("cols=")]
    cols = next((int(a[5:]) for a in sys.argv[4:] if a.startswith("cols=")), 2)
    ims = []
    for a in rest:
        p, _, label = a.partition(":")
        im = Image.fromarray((develop(read(p, w), ex).clip(0, 1) * 255 + 0.5).astype(np.uint8))
        if label:
            f = ImageFont.truetype(FONT, max(12, w // 45))
            d = ImageDraw.Draw(im)
            b = d.textbbox((0, 0), label, font=f)
            d.rectangle((0, 0, b[2] + 16, b[3] + 10), fill=(0, 0, 0))
            d.text((8, 4), label, font=f, fill=(255, 255, 255))
        ims.append(im)
    h = ims[0].height
    rows = -(-len(ims) // cols)
    sheet = Image.new("RGB", (w * cols, h * rows))
    for i, im in enumerate(ims):
        sheet.paste(im, (i % cols * w, i // cols * h))
    sheet.save(out)
