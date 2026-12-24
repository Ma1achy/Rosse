"""outlines.py OUT.png: black shapes of the records in rows, each row to one scale, a grown person beside each. 'offline drawing' is written on it."""
import subprocess, sys, re, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); B = H + '/target/release/instruments'; F = lambda s: ImageFont.load_default(size=s)
ROWS = [ # pixels a metre, height of the row, [(id, side)]
 (58, 330, 'ring-sphere hand-lens:300 noon-lens:230 snout-shell cold-well flat-swarmer:300 three-lights:350 sun-passage@skip'.split()),
 (17, 420, 'sight-avenue:310 shade-scale:300 ladder-mirror:300 mast-lens:310 great-lens:290 horseshoe-mirror:250'.split()),
 (13.5, 330, 'reed-ring whisper-bowl stone-conch:330 shake-web plumb-hall ringed-probe:350 tube-eye:350 cold-mirror:350 weather-eye:350 word-bearer:350'.split()),
 (6.2, 400, 'hex-ten:300 hex-giant:300 great-ear:300 three-arm-array:300 sun-tower:300 ear-wall:235 turn-weight cloud-kite spin-pool'.split()),
 (0.82, 260, 'valley-bowl crater-net storm-crown petal-shade:350:70 orbit-wide-ear night-flower:350'.split())]
def shape(a):
    ppm, s = a; q = s.split(':'); i = q[0]; f = f'{H}/out/ol/{i}.pgm'; subprocess.run([B, 'outline', f, i, str(ppm)] + q[1:], check=True, stderr=subprocess.DEVNULL); return i, read(f)
def read(f): up = float(re.search(rb'# (\S+)', open(f, 'rb').read(200)).group(1)); return Image.open(f).convert('L'), up
SPACE = 'flat-swarmer three-lights ringed-probe tube-eye cold-mirror weather-eye word-bearer night-flower orbit-wide-ear petal-shade'.split(); W = 1920 * 2; pad = 60; ink = (18, 18, 20); paper = (233, 230, 222); y = 150; parts = []
for ppm, h, l in ROWS:
    l = [s for s in l if '@' not in s]
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(shape, [(ppm * 1.0, s) for s in l]))
    subprocess.run([B, 'body', H + '/out/ol/body.pgm', str(ppm)], check=True); parts.append((ppm, got, read(H + '/out/ol/body.pgm')))
rows = []
for ppm, got, man in parts:
    x = pad; row = []; line = []
    for i, (im, up) in got:
        w = max(im.width, len(i) * 13 - man[0].width) + man[0].width + 34
        if x + w > W - pad and line: row.append(line); line = []; x = pad
        line.append((i, im, im.height if i in SPACE else up, x)); x += w + 34
    row.append(line); rows.append((ppm, row, man))
total = 170 + sum(max(max(u, 60) for _, _, u, _ in l) + max(max(im.height - u, 0) for _, im, u, _ in l) + 96 for _, r, _ in rows for l in r)
s = Image.new('RGB', (W, int(total)), paper); d = ImageDraw.Draw(s); d.text((pad, 36), 'Instruments: outlines, each row to one scale, a person of 1.75 m beside each', font=F(44), fill=ink); d.text((pad, 96), 'offline drawing. Craft in space are drawn as if set down on the ground line.', font=F(28), fill=(90, 88, 84)); y = 150
for ppm, r, man in rows:
    for l in r:
        top = max(max(u, 60) for _, _, u, _ in l); low = max(max(im.height - u, 0) for _, im, u, _ in l); g = y + int(top) + 20
        _ = 'flat-swarmer three-lights ringed-probe tube-eye cold-mirror weather-eye word-bearer night-flower orbit-wide-ear petal-shade'.split()
        for i, im, up, x in l:
            oy = g - int(up) 
            s.paste(ink, (x, oy), im); s.paste(ink, (x + im.width + 10, g - int(man[1])), man[0]); d.text((x, g + int(low) + 6), i, font=F(24), fill=ink)
        d.line([(pad, g), (W - pad, g)], fill=(150, 146, 138), width=1); m = 10 if ppm > 5 else 100; m = 2 if ppm > 40 else m; bx = W - pad - m * ppm; d.line([(bx, y + 14), (W - pad, y + 14)], fill=ink, width=4); d.text((bx, y + 20), f'{m} m', font=F(24), fill=ink); y = g + int(low) + 76
s = s.crop((0, 0, W, y)); s.save(sys.argv[1]); print(s.size)
