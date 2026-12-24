"""python sheet_star.py size -> the four stages in visible light and in the band that holds the line."""
import sys, time; from arc import *
from PIL import Image, ImageDraw, ImageFont
STAR26 = planck(L26, 5000.) * BAND
def font(s):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
    except OSError: return ImageFont.load_default(size=s)
def label(im, xy, text, s=26, fill=(222, 222, 222)): d = ImageDraw.Draw(im); d.multiline_text(xy, text, fill=fill, font=font(s), stroke_width=2, stroke_fill=(0, 0, 0), spacing=6)
def band26(L, cam, through, line, ev=.22, dark=300.): return D.film(D.glare(heat(L, cam, through)[..., None] / STAR26 * ev * HEAT + line[..., None] / STAR26 * ev / dark * LINE, cam.deg, 1.))
if __name__ == '__main__':
    z = int(sys.argv[1]); L = sun(); cam = Camera(unit(np.array([1, .2, .30])) * 9, fov=17.5, w=z, h=z, ss=2 if z < 1000 else 3); ph = L.photosphere(cam)[..., :3]; cols = []
    for r, kw in zip(records(years=['0', 'early:0.012', 'bloom:0.36', 'collapse:0.12']), ({}, {}, {}, dict(rot=1., soft=.30))):
        T = time.time(); v = Mat(L, r['cover'], **kw).view(cam)[..., :1]; g = Arc(L, r, planet=-.95).draw(cam); vis = ph * v * np.exp(-g[..., 1:])
        cols.append((r, D.develop(vis, 1.75, L.white.max(), cam.deg, 1.), band26(L, cam, v[..., 0].astype(float), g[..., 0]))); print(r['stage'], r['year'], time.time() - T, g[..., 0].max() / STAR26, g[..., 1].max(), flush=True)
    im = Image.fromarray((np.concatenate([np.concatenate([c[1] for c in cols], 1), np.concatenate([c[2] for c in cols], 1)], 0).clip(0, 1) * 255).astype(np.uint8)); s = z // 36
    for i, (r, _, _) in enumerate(cols): label(im, (i * z + s, s), f"{r['stage'].upper()}   year {r['year']:.0f}   {r['cover'] * 100 if r['cover'] > 1e-6 else 0:.3g} % of the light held back", s)
    label(im, (s, z - 2 * s), 'Visible light, one exposure for all four', int(s * .85)); label(im, (s, 2 * z - 4 * s), 'FALSE COLOUR, filter 25.75-26.25 µm\namber: heat     blue: drive line, exposed 1/300 of the heat', int(s * .85)); im.save(OUT + '/stages.png')
