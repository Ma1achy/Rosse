"""Rock faces in a picture, measured: tone, shadow, contrast at each size, and whether detail runs in lines.
python3 relief.py NAME=picture.png:x0,y0,x1,y1 ...   (a box that holds rock only, in shares of the picture)
Each box is brought to 512 px across its shorter side, so sizes are shares of the wall, alike for any camera."""
import sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

def lin(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def blur(a, s):
    f = np.fft.rfft2(np.pad(a, 64, mode='reflect')); h, w = a.shape[0] + 128, a.shape[1] + 128
    g = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2))
    return np.fft.irfft2(f * g, s=(h, w))[64:-64, 64:-64]
def face(path, box):
    im = Image.open(path).convert('RGB'); w, h = im.size; im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    s = 512 / min(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = lin(np.asarray(im, float) / 255); y = c @ [.2126, .7152, .0722]; l = np.log(y + .004)
    o = {}; q = np.percentile(y, [1, 10, 50, 90, 99]); o['mid'] = 255 * np.median(np.asarray(im.convert('L'), float) / 255)
    o['dark'] = np.mean(y < .33 * q[3]); o['deep'] = np.mean(y < .12 * q[3]); o['p90/10'] = q[3] / max(q[1], 1e-4)
    b = [l] + [blur(l, k) for k in (1, 2, 4, 8, 16, 32, 64)]
    for i, n in enumerate(('c2', 'c4', 'c8', 'c16', 'c32', 'c64', 'c128')): o[n] = np.std(b[i] - b[i + 1])
    # lines: strength of the structure tensor's leading direction over blocks, and how level that direction is on average
    g = blur(l, 1.2); gy, gx = np.gradient(g); xx, yy, xy = (blur(v, 12) for v in (gx * gx, gy * gy, gx * gy)); t = np.sqrt((xx - yy) ** 2 + 4 * xy ** 2) / (xx + yy)
    o['lined'] = float(np.mean(t)); o['level'] = float(np.mean(gy * gy) / np.mean(gx * gx)); m = c.reshape(-1, 3).mean(0); o['r/b'] = m[0] / m[2]
    return o
if __name__ == '__main__':
    first = True
    for a in sys.argv[1:]:
        n, r = a.split('=', 1); p, b = r.rsplit(':', 1); o = face(p, [float(v) for v in b.split(',')])
        if first: print('| face | ' + ' | '.join(o) + ' |\n|' + '---|' * (len(o) + 1)); first = False
        print(f'| {n} | ' + ' | '.join(f'{v:.0f}' if k == 'mid' else f'{v:.2f}' for k, v in o.items()) + ' |')
