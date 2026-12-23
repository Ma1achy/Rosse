"""sheets.py <out dir> <view> <spread> <spacing> <frames> [versions]: truth, versions and their difference from truth, every view 1152 px wide (3 x the pixels, not smoothed)."""
import sys, os, numpy as np, psf as M, scene as S, real as R
from PIL import Image, ImageDraw, ImageFont
NAME = dict(A='A  today: rays averaged in 2 x 2 blocks, stepped up, then the whole blur', B='B  each block of pixels aims its own rays by the spread', C='C  every ray spread by the telescope\'s own blur', E='E  core by rays, wings by a blur', F='F  today\'s rays, then only the blur still missing', H='H  every ray with the stars\' small spot, then one shared finishing blur')
def tone(T): m = T.mean((0, 1)); k = np.quantile((T / m).mean(-1), .995); return lambda I: np.clip(np.arcsinh(6 * np.maximum(I / m, 0) / k) / np.arcsinh(6), 0, 1) * 255
def cell(a, s, z=3):
    im = Image.fromarray(np.clip(np.round(a), 0, 255).astype('u1')).resize((a.shape[1] * z, a.shape[0] * z), 0); o = Image.new('RGB', (im.width, im.height + 40), (18, 18, 18)); o.paste(im, (0, 40)); ImageDraw.Draw(o).text((10, 7), s, fill=(235, 235, 235), font=ImageFont.load_default(22)); return o
def sheet(cells, cols, f):
    w, h = cells[0].size; o = Image.new('RGB', (cols * (w + 8) - 8, -(-len(cells) // cols) * (h + 8) - 8)); [o.paste(c, (i % cols * (w + 8), i // cols * (h + 8))) for i, c in enumerate(cells)]; o.save(f, quality=90); print(f, o.size)
def draw(out, view, spread, s, fr, versions='ABCFH', kind='true'):
    P = R.spreads(spread); L = R.field(view, kind); T = R.field(view, 'true').truth(P); t = tone(T); d = lambda I: 128 + 4 * (t(I) - t(T)); cells = [cell(t(T), f'{view}, {spread} spread: truth, a ray every half pixel'), cell(d(T), 'difference from truth, 4 x display levels; grey = none')]
    for v in versions: I = M.VERSIONS[v](L, P, L.h, L.w, s, fr); e = R.score(I, T); cells += [cell(t(I), NAME[v]), cell(d(I), f"{v}: {fr / s ** 2:g} rays a pixel in {fr} frame{'s' * (fr > 1)}, error {100 * e['rms']:.1f}%")]
    sheet(cells, 2, f'{out}/{view}-{spread}-{fr}-frames{"" if kind == "true" else "-" + kind}.jpg')
if __name__ == '__main__': a = sys.argv; draw(a[1], a[2], a[3], int(a[4]), int(a[5]), *a[6:])
