"""Pictures from the raw files: python3 sheet.py film IN OUT.png [stops] | grid OUT.png COLS LABELS IN... | shapes IN OUT.png COLS. Uses the shared film step of ../living-ground/develop.py."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../living-ground'))
def font(s):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default(s)
def film(p, stops=0.0):
    import develop as d
    a, m = d.load(p)
    if m[7] > 0:  # heat band: radiance at 10.5 um shown as a grey scale from cold to warm, the range printed on the sheet
        l = 10.5; T = 14387.77 / l / np.log1p(1.19104e8 / l ** 5 / np.maximum(a[..., 0], 1e-6)) - 273.15; v = np.clip((T + 5) / 45, 0, 1); return Image.fromarray((np.stack([v] * 3, -1) * 255).astype(np.uint8))
    r = d.film(a, m, stops, 0.0, 0.22, 1); r = np.asarray(r[0] if isinstance(r, tuple) else r); return Image.fromarray(r if r.dtype == np.uint8 else (np.clip(r, 0, 1) * 255 + .5).astype(np.uint8))
def shapes(p, out, cols):
    L = open(p + '.txt').read().split('\n'); w, h = map(int, L[0].split()); n = [x.split('\t') for x in L[1:] if x]; d = np.fromfile(p, np.uint8).reshape(-1, h, w); rows = -(-len(n) // cols); H = h + 34; S = Image.new('L', (cols * w, rows * H), 255); D = ImageDraw.Draw(S); f = font(15)
    for i, q in enumerate(n):
        x, y = i % cols * w, i // cols * H; S.paste(Image.fromarray(d[i]), (x, y)); D.text((x + w / 2, y + h + 14), f'{q[0]}   {float(q[1]) * 100:.0f} cm', 60, f, 'mm')
    S.save(out); print(S.size)
def grid(out, cols, labels, files, stops=0.0):
    im = [film(f, stops) if f.endswith('.raw') else Image.open(f).convert('RGB') for f in files]; w, h = im[0].size; rows = -(-len(im) // cols); b = 30 if labels else 0; S = Image.new('RGB', (cols * w, rows * (h + b)), (245, 245, 243)); D = ImageDraw.Draw(S); f = font(max(14, min(20, w // 22)))
    for i, m in enumerate(im):
        x, y = i % cols * w, i // cols * (h + b); S.paste(m, (x, y))
        if labels: D.text((x + w / 2, y + h + b / 2), labels[i], (40, 40, 40), f, 'mm')
    S.save(out); print(S.size)
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'film': film(a[2], float(a[4]) if len(a) > 4 else 0).save(a[3])
    elif a[1] == 'shapes': shapes(a[2], a[3], int(a[4]))
    elif a[1] == 'grid': grid(a[2], int(a[3]), a[4].split('|') if a[4] != '-' else None, a[5:])
