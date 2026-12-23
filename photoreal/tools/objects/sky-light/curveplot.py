"""The speed-against-error chart. python3 curveplot.py OUT.png   (reads out/curve by way of curves.py)"""
import sys, math, curves as C
from PIL import Image, ImageDraw, ImageFont
f = lambda s, b='Regular': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf', s)
ink, ink2, grid = '#191919', '#666666', '#e6e6e6'
S = [('Six directions, from a clear sky', '#257de0', [(k, C.err(f'six{k}')[1]) for k in (1, 2, 4, 8, 16, 32)]), ('24 directions, from a clear sky', '#f47230', [(k, C.err(f'cold{k}')[1]) for k in (1, 2, 4, 8, 16, 32)]),
     ('Ours: 24 directions, coarse start and correction', '#00b894', [(2, C.err('tol0.01')[1]), (8 / 3, C.err('tol0.003')[1]), (10 / 3, C.err('cell1')[1])])]      # passes: means over the three places, from out/curve.log
W, H, L, T, R, B = 1800, 1120, 130, 230, 1500, 960; I = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(I); X = lambda k: L + (R - L) * math.log2(k) / 5; Y = lambda e: B - (B - T) * e / 40
d.text((L - 80, 40), 'Three passes with a coarse start do the work of sixteen', font=f(44, 'SemiBold'), fill=ink); d.text((L - 80, 104), "Error of brightness against the traced truth, rms %, its noise taken off. Mean of five regions: lit, shaded, core, twilight, fog", font=f(27), fill=ink2)
for e in range(0, 41, 10): d.line((L, Y(e), R, Y(e)), fill=grid if e else '#b0b0b0', width=2); d.text((L - 18, Y(e)), f'{e}', font=f(27), fill=ink2, anchor='rm')
for k in (1, 2, 4, 8, 16, 32): d.text((X(k), B + 18), f'{k}', font=f(27), fill=ink2, anchor='mt')
d.text(((L + R) / 2, B + 66), 'Passes over the finest block (log scale; a count of work, not a timing)', font=f(27), fill=ink2, anchor='mt')
for n, c, p in S:
    q = [(X(a), Y(b)) for a, b in p]; d.line(q, fill=c, width=5, joint='curve')
    for x, y in q: d.ellipse((x - 13, y - 13, x + 13, y + 13), fill='#ffffff'); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c)
for i, (n, c, p) in enumerate(S): y = 172 ; x = L - 80 + (0, 510, 1000)[i]; d.line((x, y + 16, x + 40, y + 16), fill=c, width=5); d.text((x + 52, y), n, font=f(25), fill=ink)
d.text((X(32) + 26, Y(S[0][2][-1][1])), f'Six directions {S[0][2][-1][1]:.0f} %', font=f(27), fill=ink, anchor='lm'); d.text((X(32) + 26, Y(S[1][2][-1][1])), f'24 directions {S[1][2][-1][1]:.0f} %', font=f(27), fill=ink, anchor='lm'); d.text((X(10 / 3), Y(S[2][2][-1][1]) + 26), f'Ours {S[2][2][-1][1]:.0f} %', font=f(27, 'SemiBold'), fill=ink, anchor='mt')
I.save(sys.argv[1])
