"""Harms marked pictures with real codecs and asks the reader what is left.
   harm.py <folder of PNG pictures> <work folder> <result.jsonl> [--only name,name] [--harms a,b] [--strength 1] [--effort 0]"""
import argparse, glob, io, json, os, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
NODE = ['node', '--experimental-strip-types', '--no-warnings', os.path.join(HERE, 'node.ts')]

def codec(i, fmt, **k):
    b = io.BytesIO(); (i.convert('RGB') if fmt == 'JPEG' else i).save(b, fmt, **k); b.seek(0); return Image.open(b).convert(i.mode if fmt != 'JPEG' else 'RGB')
jpg = lambda q, sub=2: lambda i: codec(i, 'JPEG', quality=q, subsampling=sub)
webp = lambda q: lambda i: codec(i, 'WEBP', quality=q)
avif = lambda q: lambda i: codec(i, 'AVIF', quality=q)
def scale(f, how=Image.LANCZOS): return lambda i: i.resize((round(i.width * f), round(i.height * f)), how)
def longest(n): return lambda i: i if max(i.size) <= n else i.resize((round(i.width * n / max(i.size)), round(i.height * n / max(i.size))), Image.BICUBIC)
def crop(share, x=.37, y=.61):
    def go(i):
        w, h = round(i.width * share ** .5), round(i.height * share ** .5); a, b = round((i.width - w) * x), round((i.height - h) * y)
        return i.crop((a, b, a + w, b + h))
    return go
def turn(d): return lambda i: i.rotate(d, Image.BICUBIC, expand=True, fillcolor=(255,) * 3 + (255,) * (i.mode == 'RGBA'))
def gain(k, add=0, gamma=1., rgb=(1, 1, 1)):
    def go(i):
        a = np.asarray(i.convert('RGB')).astype(np.float32) / 255
        return Image.fromarray((np.clip((a ** gamma) * k * np.array(rgb, np.float32) + add, 0, 1) * 255 + .5).astype(np.uint8))
    return go
def noise(s):
    def go(i): a = np.asarray(i.convert('RGB')).astype(np.float32); return Image.fromarray(np.clip(a + np.random.default_rng(5).normal(0, s, a.shape) + .5, 0, 255).astype(np.uint8))
    return go
def frame(i):
    o = Image.new('RGB', (i.width + 80, i.height + 220), (250, 250, 250)); o.paste(i.convert('RGB'), (40, 40))
    d = ImageDraw.Draw(o); f = i.height // 14
    d.text((60, i.height + 70), 'Look what I found out there!', fill=(20, 20, 20), font_size=60); d.text((60, 80), 'caption on the picture', fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), font_size=f); return o
def page(width):
    def go(i):
        """A browser window on a 2x screen, 2880 x 1800 pixels, that shows the picture `width` wide."""
        o = Image.new('RGB', (2880, 1800), (24, 26, 32)); d = ImageDraw.Draw(o); j = i.convert('RGB').resize((width, round(i.height * width / i.width)), Image.BILINEAR)
        for k in range(26): d.text((60, 90 + 64 * k), 'word ' * (3 + k * 7 % 5), fill=(190, 195, 205), font_size=28)
        o.paste(j, (560, 173)); d.rectangle((0, 0, 2880, 70), fill=(60, 62, 70)); return o
    return go
def photo(lean, q=80):
    def go(i):
        """A phone's picture of a screen: glow, lean, grid of sub-pixels, blur, uneven light, noise, JPEG."""
        i = i.convert('RGB'); W, H = 2400, round(2400 * i.height / i.width); s = i.resize((W, H), Image.BICUBIC); r = np.random.default_rng(9)
        a = (np.asarray(s).astype(np.float32) / 255) ** 2.2
        a[:, :, 0] *= 1 - .12 * (np.arange(W) % 3 == 0); a[:, :, 2] *= 1 - .12 * (np.arange(W) % 3 == 1); a *= (1 - .1 * (np.arange(H) % 3 == 2))[:, None, None]
        s = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8))
        w, h = 2600, round(2600 * .75); m = .06 * w; k = lean; hh = (w - 2 * m) * H / W; t = (h - hh) / 2
        to = [(m, t + k * hh * .5), (w - m, t - k * hh * .2), (w - m * 1.3, t + hh + k * hh * .3), (m * 1.4, t + hh - k * hh * .4)]; at = [(0, 0), (W, 0), (W, H), (0, H)]
        M, b = [], []
        for (x, y), (u, v) in zip(to, at): M += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
        s = s.transform((w, h), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(M, float), np.array(b, float))), Image.BICUBIC, fillcolor=(12, 12, 14)).filter(ImageFilter.GaussianBlur(1.1))
        a = (np.asarray(s).astype(np.float32) / 255) ** 2.2; yy, xx = np.mgrid[0:h, 0:w] / w
        a = a * (.82 + .2 * xx - .12 * yy)[..., None] * np.array([1.04, 1, .93]) + .012; a = a + r.normal(0, 1, a.shape) * np.sqrt(a * 1.2e-4 + 4e-6)
        return codec(Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)), 'JPEG', quality=q)
    return go
def then(*f):
    def go(i):
        for g in f: i = g(i)
        return i
    return go
same = lambda i: i
HARMS = {
 'none': same, 'jpeg95': jpg(95), 'jpeg85': jpg(85), 'jpeg75': jpg(75), 'jpeg60': jpg(60), 'jpeg40': jpg(40), 'webp90': webp(90), 'webp75': webp(75), 'webp50': webp(50), 'avif80': avif(80), 'avif60': avif(60),
 'scale200': scale(2), 'scale75': scale(.75), 'scale50': scale(.5), 'scale33': scale(.33), 'scale25': scale(.25), 'nearest70': scale(.7, Image.NEAREST),
 'crop75': crop(.75), 'crop50': crop(.5), 'crop30': crop(.3), 'crop15': crop(.15), 'shift': lambda i: i.crop((13, 7, i.width, i.height)),
 'turn90': lambda i: i.transpose(Image.ROTATE_90), 'turn1': turn(1), 'turn5': turn(5), 'turn20': turn(20), 'mirror': lambda i: i.transpose(Image.FLIP_LEFT_RIGHT),
 'brighter': gain(1.25), 'darker': gain(.7), 'contrast': gain(1.4, -.2), 'gamma': gain(1, 0, .8), 'warm': gain(1, 0, 1, (1.08, 1, .85)), 'grey': lambda i: i.convert('L').convert('RGB'),
 'blur1': lambda i: i.filter(ImageFilter.GaussianBlur(1)), 'blur2': lambda i: i.filter(ImageFilter.GaussianBlur(2)), 'sharpen': lambda i: i.filter(ImageFilter.UnsharpMask(2, 100, 2)), 'noise4': noise(4), 'noise10': noise(10),
 'frame': frame, 'page1400': page(1400), 'page2200': page(2200),
 'scale50+jpeg75': then(scale(.5), jpg(75)), 'crop50+jpeg75': then(crop(.5), jpg(75)), 'crop30+scale50+jpeg85': then(crop(.3), scale(.5), jpg(85)), 'turn5+jpeg75': then(turn(5), jpg(75)), 'page1400+jpeg75': then(page(1400), jpg(75)), 'mirror+crop50+webp75': then(lambda i: i.transpose(Image.FLIP_LEFT_RIGHT), crop(.5), webp(75)),
 'set-mild': then(longest(2560), jpg(90)), 'set-typical': then(longest(1280), jpg(75)), 'set-harsh': then(crop(.8, .5, .5), longest(1080), lambda i: i.filter(ImageFilter.UnsharpMask(.6, 30, 0)), jpg(60), jpg(70)),
 'social-mild': then(longest(2560), jpg(87)), 'social-typical': then(longest(2048), jpg(80)), 'social-harsh': then(longest(1080), jpg(70)), 'social-chat': then(longest(1600), jpg(75)),
 'social-twice': then(longest(2048), jpg(80), longest(1600), jpg(75)), 'photo': photo(0), 'photo-lean': photo(.05),
}
def png(i, path): i.save(path, compress_level=1)

class Reader:
    def __init__(self, effort): self.p = subprocess.Popen(NODE + ['serve', str(effort)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def ask(self, i):
        i = i.convert('RGBA'); self.p.stdin.write(struct.pack('<II', *i.size) + i.tobytes()); self.p.stdin.flush(); return json.loads(self.p.stdout.readline())

def main():
    q = argparse.ArgumentParser(); q.add_argument('src'); q.add_argument('work'); q.add_argument('out'); q.add_argument('--only', default=''); q.add_argument('--harms', default=''); q.add_argument('--strength', type=float, default=1); q.add_argument('--effort', type=int, default=0); q.add_argument('--every', type=int, default=1)
    a = q.parse_args(); os.makedirs(a.work, exist_ok=True)
    files = sorted(glob.glob(a.src + '/*.png'))[::a.every]
    if a.only: files = [f for f in files if any(n in f for n in a.only.split(','))]
    jobs = [[f, os.path.join(a.work, os.path.basename(f)), 1 + k, a.strength] for k, f in enumerate(files)]
    marks = []
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(lambda j: json.loads(subprocess.run(NODE + ['mark'], input=json.dumps(j), capture_output=True, text=True, check=True).stdout), [jobs[k::4] for k in range(4) if jobs[k::4]]): marks += r
    want = {m[0]: m for m in marks}; harms = a.harms.split(',') if a.harms else list(HARMS); todo = [(f, h) for f in want for h in harms]
    readers = [Reader(a.effort) for _ in range(4)]; out = open(a.out, 'w'); tally = {h: [0, 0, 0, 0, 0] for h in harms}; bad = {h: [] for h in harms}
    def run(k):
        for f, h in todo[k::4]:
            r = readers[k].ask(HARMS[h](Image.open(f).convert('RGB'))); m = want[f]
            core = r['core'] == m[2]; full = core and r['view'] == m[3] and r['edits'] == m[4]; wrong = (r['core'] is not None and not core) or (core and any(r[n] is not None and r[n] != m[x] for n, x in (('view', 3), ('edits', 4))))
            name = os.path.basename(f)[:-4]; t = tally[h]; t[0] += 1; t[1] += core; t[2] += full; t[3] += wrong; t[4] += r['ms']
            if not core: bad[h].append(name)
            out.write(json.dumps({'picture': name, 'harm': h, 'core': core, 'all': full, 'wrong': wrong, 'ms': r['ms'], 'sure': r['sure'], 'best': r['best'], 'score': r['score']}) + '\n'); out.flush()
    with ThreadPoolExecutor(4) as pool: list(pool.map(run, range(4)))
    print('mark ms', round(max(m[1] for m in marks)))
    for h, t in tally.items(): print(f'{h:24s} {t[0]:3d} core {t[1]:3d} all {t[2]:3d} wrong {t[3]} {t[4] / max(1, t[0]):6.0f} ms  lost: {" ".join(bad[h])}')
if __name__ == '__main__': main()
