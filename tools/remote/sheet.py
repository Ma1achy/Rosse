"""OLD | NEW of raw light, the same scale for both, no film: sheet.py OUT.png OLDDIR NEWDIR ID..."""
import sys, json, pathlib, numpy as np
from PIL import Image, ImageDraw
out, old, new, ids = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), sys.argv[4:]; rows = []
for n in ids:
    o = np.load(old / (n + '.npy'))[..., :3].astype(float); f = new / (n + '.f32'); x = np.fromfile(f, np.float32).reshape(*o.shape[:2], 4)[..., :3].astype(float) if f.exists() else np.zeros_like(o)
    k = np.quantile(o[o > 0], .97) if (o > 0).any() else 1; im = np.concatenate([1 - np.exp(-np.maximum(v, 0) / k * 1.5) for v in (o, x)] + [np.minimum(np.abs(x - o) / k * 10, 1)], 1) ** (1 / 2.2); p = Image.fromarray((255 * im).astype(np.uint8)); d = ImageDraw.Draw(p); d.text((6, 6), 'OLD ' + n, fill='white'); d.text((o.shape[1] + 6, 6), 'NEW', fill='white'); rows.append(p)
w = max(r.width for r in rows); s = Image.new('RGB', (w, sum(r.height for r in rows))); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height
s.save(out)
