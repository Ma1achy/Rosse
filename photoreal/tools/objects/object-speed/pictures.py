"""Picture sheets: python pictures.py OUT disc|hole|lit|jet|lobe|shell|crowd|sizes|clip. Above: the owner's own renderer (or small even steps for the
shell). Below: the shared march at its default. Then their difference in exposed
light (1 = white before the film curve), 3 and 30 times, grey where they agree.
Developed like a camera: true light, the eye's glare, a film curve (stars-look's develop.py)."""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from run import run
import try_jet as J, try_shell as S
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/.cache/src/jets-2/photoreal/tools/objects/jets-nuclei')
from look import sky                       # a star field; both branches have modules called look and develop, so the second is loaded by its path
import importlib.util as U; _s = U.spec_from_file_location('develop_eye', H + '/.cache/src/compact-look-2/photoreal/tools/objects/stars-look/develop.py'); D = U.module_from_spec(_s); _s.loader.exec_module(D)
Y = np.array([.2126, .7152, .0722]); O = sys.argv[1]; os.makedirs(O + '/linear', exist_ok=True)


def stars(w, h, seed=5): b = sky(w, h, .1, seed, stars=22000, faint=25, bright=15.5, gal=6000); return b / np.sort(b.max(-1).ravel())[-60]
def note(im, *lines): d = ImageDraw.Draw(im); [d.text((20, y), t, fill=(215, 215, 215), font=ImageFont.load_default(size=22), stroke_width=2, stroke_fill=(0, 0, 0)) for y, t in lines]; return im
def show(x, shows, white, stops, pix, wb=None, back=None):
    x = x / (np.array(wb) / (np.array(wb) @ Y)) if wb is not None else x; y = x / white * .18 * 2.**stops
    if back is not None: y = y + back * shows * .5
    return D.film(D.glare(y.astype(np.float64), np.degrees(pix)))
def rgb8(a): g = np.random.default_rng(0); return (np.clip(a, 0, 1) * 255 + g.random(a.shape)).clip(0, 255).astype(np.uint8)


def pair(name, truth, ours, shows, white, stops, pix, wb=None, who='', what=''):
    h, w = truth.shape[:2]; b = stars(w, h); sh = shows; A = rgb8(show(truth, sh, white, stops, pix, wb, b)); B = rgb8(show(ours, sh, white, stops, pix, wb, b)); lift = lambda n: np.clip(127.5 + 255 * n * .18 * 2.**stops / white * (ours - truth), 0, 255).astype(np.uint8)
    im = Image.fromarray(np.concatenate([A, B, lift(3), lift(30)])); note(im, (14, who), (h + 14, what), (2 * h + 14, 'Ours minus theirs in exposed light, 3 times'), (3 * h + 14, 'The same, 30 times')).save('%s/%s.png' % (O, name)); np.savez_compressed('%s/linear/%s.npz' % (O, name), ours=ours.astype(np.float16), theirs=truth.astype(np.float16), shows=sh.astype(np.float16), white=white, stops=stops); print(name, 'light', ours.sum() / truth.sum())


def disc(k):
    r = json.load(open('data/%s.json' % k)); t = np.load('.cache/in/%s.npz' % k)['truth'] / r['white']; a = run([dict(cam=r['cam'], objects=[dict(kind='layer')])], dict(discs=[k], jet=False, shells=[]))[0]; m = a['reads'] > 0; h = a['light'] @ Y > 0
    pair(k, t, a['light'], a['shows'], 1., r['stops'], r['cam']['pix'], r['wb'], "Feeding disc: compact-look-2's own renderer, %.0f places a ray in its gas, 9 rays a pixel" % (r['steps'][1] / max(m.mean(), 1e-9)), 'The shared march: %.1f stored reads and %.1f places a covered pixel, 1 ray a pixel' % (a['reads'][m].mean(), a['places'][m].mean())); del h


def jet(v):
    t = J.truth(v)[..., :3]; e = 3 if v == 'lobe' else 1; c = J.cam(v); a = run([dict(cam=c, objects=[J.obj()], set=dict(every=e))], J.MK)[0]; L, s = a['light'], a['shows']; n = a['reads'].sum() / 1.44e6 / max((a['reads'] > 0).mean(), 1e-9)
    if e > 1:
        from scipy.ndimage import map_coordinates as M
        y, x = np.mgrid[:900, :1600]; q = [(y + .5 - 450) / e + L.shape[0] / 2 - .5, (x + .5 - 800) / e + L.shape[1] / 2 - .5]; L, s = [np.stack([M(b[..., i], q, order=3, mode='nearest') for i in range(3)], -1) for b in (L, s)]
    pair('jet_' + v, t, L, s, np.percentile(t @ Y, 99.3), 2.6, c['pix'], None, "Young star's jet: jets-2's own renderer, dense volume, 8 cubic reads a step, 4 rays a pixel", 'The shared march: %.1f stored reads a covered pixel%s' % (n, ', one ray for 3 x 3 pixels because a cell covers five' if e > 1 else ''))


def shell(): t = S.truth(0, 'full') @ np.array(S.colours(S.SH[0])); c = S.cam(*S.VIEW['full'], S.SH[0]['most']); a = run([dict(cam=c, objects=[S.obj(0)])], dict(discs=[], jet=False, shells=['data/shell0.bin']))[0]; m = a['reads'] > 0; pair('shell', t, a['light'], a['shows'], np.percentile(t @ Y, 99), 1.8, c['pix'], None, 'Remnant from the variety branch: small even steps, 4 rays a pixel', 'The shared march: %.1f stored reads a covered pixel' % a['reads'][m].mean())


def crowd(): L = np.load('.cache/crowd.npy'); w = np.percentile((L @ Y)[(L @ Y) > 0], 90); h, W = L.shape[:2]; Image.fromarray(rgb8(show(L, np.ones_like(L), w, 1.5, .0005, None, stars(W, h) * .3))).resize((2 * W, 2 * h), Image.NEAREST).crop((0, 0, 2 * W, 2 * h)).save(O + '/crowd.png')


def sizes():
    from same_light import KIND, view, gains
    rows = []
    for k, (o, mk, R, _) in KIND.items():
        jobs = []; 
        for px in (240, 60, 24, 12, 6, 4, 2): c, a = view(R, px, 480 if px == 240 else 160); jobs.append((c, a, px))
        c, a = view(R, 40, 96); m = run([dict(cam=c, objects=[dict(o, total=[0, 0, 0])])], mk)[0]['light']; tot = m.sum((0, 1)) * a; o = dict(o, gain=gains(o, mk, R)[0]) if k == 'bricks' else o; Lm = m @ Y; y, x = np.indices(Lm.shape) - 47.5; sp = float(np.sqrt((Lm * (x * x + y * y)).sum() / Lm.sum() / 2 * a)); res = run([dict(cam=c, objects=[dict(o, total=tot.tolist(), spread=sp)]) for c, a, _ in jobs], mk); w = np.percentile((res[0]['light'] @ Y)[(res[0]['light'] @ Y) > 0], 85)
        tiles = [np.asarray(Image.fromarray(rgb8(show(z['light'], None, w, 1.8, .0004))).resize((480, 480), Image.NEAREST)) if z['light'].shape[0] < 480 else rgb8(show(z['light'], None, w, 1.8, .0004)) for z in res]; im = Image.fromarray(np.concatenate(tiles, 1)); note(im, *[(14, '')]); d = ImageDraw.Draw(im); [d.text((480 * i + 14, 14), 'radius %d px%s' % (px, '' if i == 0 else ', shown 3x'), fill=(215, 215, 215), font=ImageFont.load_default(size=22)) for i, (_, _, px) in enumerate(jobs)]; rows.append(np.asarray(im))
    Image.fromarray(np.concatenate(rows)).save(O + '/sizes.png')


def clip(n=36):
    r = json.load(open('data/disc.json')); c = dict(r['cam'], w=960, h=540); P = r['P']; T = 2 * np.pi / (P['gm'] * P['rd']**-1.5); f = -np.array(c['eye']); f /= np.linalg.norm(f); q = np.cross(f, [0, 0, 1.]); q /= np.linalg.norm(q); c.update(f=f.tolist(), r=q.tolist(), u=np.cross(q, f).tolist(), pix=c['pix'] * .9)
    a = run([dict(cam=c, t=1e5 + T * k / 240, objects=[dict(kind='layer')]) for k in range(n)], dict(discs=['disc'], jet=False, shells=[])); b = stars(960, 540)
    with tempfile.TemporaryDirectory() as t:
        for k, z in enumerate(a): Image.fromarray(rgb8(show(z['light'], z['shows'], 1., r['stops'], c['pix'], r['wb'], b))).save('%s/%03d.jpg' % (t, k), quality=96)
        ff = '/opt/pw-browsers/ffmpeg-1011/ffmpeg-linux'; subprocess.run('cat %s/*.jpg | %s -y -loglevel error -f image2pipe -c:v mjpeg -r 24 -i - -c:v vp8 -b:v 8M %s/disc_turning.webm' % (t, ff, O), shell=True, check=True)


a = sys.argv[2]
{'disc': lambda: disc('disc'), 'hole': lambda: disc('hole'), 'lit': lambda: disc('lit'), 'jet': lambda: jet('whole'), 'lobe': lambda: jet('lobe')}.get(a, lambda: globals()[a]())()
