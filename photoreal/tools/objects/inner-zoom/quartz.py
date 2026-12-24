"""The quartz ladder: one grain of one bed, from a hand's breadth to a nucleus. quartz.py <out folder> [w h] [quality]. Each stage shows the same place, seen by the instrument that can see it."""
import json, math, os, subprocess, sys, hashlib
import numpy as np
from PIL import Image
import dense, matter, label
sys.path.insert(0, os.path.join(dense.HERE, 'draw')); import look
S = os.path.join(dense.HERE, 'draw', 'sand'); RHOMB = 3.3434   # angstrom between sheets of the rhomb face
def run(field, mode, w, h, spp, tilt=0., ap=0., tmp='/tmp', sun=(24, 118), film=False):
    f = os.path.join(tmp, 'q-%s.f' % hashlib.md5(repr((field, mode, w, h, spp, tilt, ap, sun) + ((1,) if film else ())).encode()).hexdigest()[:12]); m = f + '.json'
    if not os.path.exists(f): r = subprocess.run([S, f, str(w), str(h), repr(field), mode, str(spp), repr(tilt), repr(ap), str(sun[0]), str(sun[1])] + (['film'] if film else []), capture_output=True, text=True, check=True); open(m, 'w').write(r.stdout or '{}')
    return look.load(f), json.loads(open(m).read() or '{}')
def beam(a, field_um, per=90, seed=1):
    """Secondary electrons: sharp to about 1.5 nm, counted, contrast set by the operator as at a real microscope."""
    a = a[..., 0]; px = field_um * 1e3 / a.shape[1]; a = dense.blur(a, 1.5 / px); m = np.median(a); a = dense.counts(a / m, per, seed); s = max((np.percentile(a, 90) - np.percentile(a, 10)) / 2.56, .03); return np.clip(.40 + (a - 1) * min(.15 / s, 2.2), 0, 1)[..., None] * np.array([1, 1, .985])
def warm(t):
    """The usual brown scale of probe pictures: brightness is height, and only that."""
    t = np.clip(t, 0, 1)[..., None]; return np.concatenate([np.clip(t * 1.75, 0, 1) ** .9, np.clip(t * 1.15 - .08, 0, 1) ** 1.05, np.clip(t * 1.25 - .42, 0, 1) ** 1.1], -1)
def ink(d, top=None, lo=0.):
    """Density by lightness alone, dark to pale."""
    t = np.clip((d - lo) / ((top or d.max()) - lo), 0, 1)[..., None]; return np.concatenate([.035 + .95 * t ** 1.12, .05 + .92 * t ** .92, .085 + .84 * t ** .74], -1)
def frame(info):
    """Rows: picture right, up, out, each in the crystal's own axes; and the summit's place in the crystal, angstrom."""
    X = np.array([info['a'], info['b'], info['c']]); R = np.array([X @ np.array(info[k]) for k in ('right', 'up', 'axis')]); return R, -(X @ np.array(info['centre_um'])) * 1e4
def sheets(h_nm, info):
    """The smooth skin meets the sheets of the crystal: a sheet is there where its middle lies under the skin. Height of the top sheet, nm."""
    R, o = frame(info); ph = (R[2] @ o) / RHOMB; d = RHOMB / 10; return (np.floor(h_nm / d + ph) - ph) * d
def atoms(info, field_A, deep, skin=None, pad=3., z0=0.):
    """Silicon and oxygen that lie under the skin near the summit, in the picture's axes. An oxygen stays if a silicon holds it; one held once carries hydrogen."""
    R, o = frame(info); o = o + R[2] * z0; r = field_A / 2 + pad; q = np.array([[x, y, z] for x in (-r, r) for y in (-r, r) for z in (-deep - 2, 6)]) @ R + o; E, P = matter.fill(matter.quartz(), q.min(0), q.max(0)); P = (P - o) @ R.T; k = (np.abs(P[:, 0]) < r) & (np.abs(P[:, 1]) < r) & (P[:, 2] > -deep - 2) & (P[:, 2] < 5); E, P = E[k], P[k]; si = E == matter.IX['Si']; h = skin(P[:, 0], P[:, 1]) if skin else np.zeros(len(P)); S_ = P[si & (P[:, 2] < h)]; O = P[~si]
    from collections import defaultdict
    g = defaultdict(list)
    for i, p in enumerate(S_): g[tuple(np.floor(p / 2).astype(int))].append(i)
    keepO, Hs = [], []
    for p in O:
        c = np.floor(p / 2).astype(int); near = [i for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) for i in g.get((c[0] + a, c[1] + b, c[2] + d), ()) if np.sum((S_[i] - p) ** 2) < 3.4]
        if near:
            keepO.append(p)
            if len(near) == 1 and p[2] > -4: v = p - S_[near[0]]; v = v / np.linalg.norm(v) + np.array([.55, .2, .5]); Hs.append(p + .96 * v / np.linalg.norm(v))
    A = [S_, np.array(keepO).reshape(-1, 3), np.array(Hs).reshape(-1, 3)]; return np.concatenate([np.full(len(a), matter.IX[e]) for a, e in zip(A, ('Si', 'O', 'H'))]), np.concatenate(A)
def probe_atoms(E, P, field, W, H, near=1.9):
    """Height of the surface where the force on the tip is constant, angstrom. The force falls off as an exponential, so the heights of atoms add in that way: smooth hills, no balls. near: 1/angstrom."""
    rad = {'Si': 1.6, 'O': 1.75, 'H': 1.25, 'C': 1.7}; out = np.zeros((H, W)); px = field / W; top = P[:, 2].max(); r = 8.5; tip = 2.4
    for e, p in zip(E, P):
        if p[2] < top - 11: continue
        cx, cy = W / 2 + p[0] / px, H / 2 - p[1] / px; x0, x1, y0, y1 = max(0, int(cx - r / px)), min(W, int(cx + r / px) + 2), max(0, int(cy - r / px)), min(H, int(cy + r / px) + 2)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.meshgrid((np.arange(x0, x1) + .5 - cx) * px, (np.arange(y0, y1) + .5 - cy) * px); q = (X * X + Y * Y) / (2 * (rad[matter.EL[e]] + tip)); out[y0:y1, x0:x1] += np.exp(near * (p[2] - top + rad[matter.EL[e]] - 1.75 - q))
    return top + np.log(out + 1e-12) / near
def trace(z, noise, seed, slope=0.):
    """What the scanner adds: each line its own small offset, thermal noise, and a hint of the fast axis."""
    g = np.random.Generator(np.random.PCG64(seed)); H, W = z.shape; return z + g.normal(0, noise, (H, 1)) * .5 + dense.blur(g.normal(0, noise, (H, W)), 1.) * 1.8 + slope * np.gradient(z, axis=1)
def scale01(z): a, b = np.percentile(z, 1), np.percentile(z, 99.5); return (z - a) / (b - a + 1e-9) * .82 + .08
MARKS = []
def stages(w, h, q=1., tmp='/tmp'):
    """Yields (field in metres, instrument, line of text, picture)."""
    lig = [(110000., 0., 0., 24, "a hand's breadth of beach sand"), (11000., 0., 200., 80, 'quartz, clear and iron-stained; feldspar, shell, garnet, iron ore'), (1300., 0., 26., 200, 'one grain, frosted by a million knocks')]
    for f, tilt, ap, spp, t in lig: a, _ = run(f, 'light', w, h, max(2, int(spp * q)), tilt, ap, tmp); yield f * 1e-6, 'light, camera' if f > 2e4 else 'light, macro lens' if f > 2e3 else 'light microscope', t, look.film(look.clean(a), .15)
    for f, t in ((210., 'the same grain: blows, chips'), (24., 'ledges of the crystal show through'), (3.2, 'one ledge 90 nm high, and a chip that stuck')): a, _ = run(f, 'sem', w, h, max(2, int(6 * q)), tmp=tmp); yield f * 1e-6, 'electrons, scanning (SEM)', t, beam(a, f)
    for f, t in ((.42, 'height, in false colour: each step a few sheets'), (.05, 'single sheets of the crystal, 0.33 nm high')):
        z, i = run(f, 'height', w, h, 1, tmp=tmp); z = sheets(dense.blur(z[..., 0], 1), i); z = dense.blur(z, max(.6, .30 / (f * 1e3 / w))); yield f * 1e-6, 'probe (AFM)', t, warm(scale01(trace(z, .02, int(f * 1e4), .8 if f > .1 else .3)))
    z, i = run(.012, 'height', 240, 240, 1, tmp=tmp); zz = z[..., 0] * 10; z0 = float(zz[120, 120]); zz = zz - z0   # the finest ledges set where the skin truly lies
    def skin(x, y): c, r = np.clip(((x / 120 + .5) * 240).astype(int), 0, 239), np.clip(((.5 - y / 120) * 240).astype(int), 0, 239); return zz[r, c]
    f = 60.; E, P = atoms(i, f, 8, skin, z0=z0); yield f * 1e-10, 'probe (AFM), atomic', 'the end of a sheet: oxygen and hydroxyl on the rhomb face', warm(scale01(trace(probe_atoms(E, P, f, w, h), .04, 5, .15)))
    f = 9.; E, P = atoms(i, f, 9.5, skin, 4., z0); me = P[np.argmin(np.sum((P * [1, 1, 1] - [0, 0, -4.]) ** 2, 1) + 1e3 * (E != matter.IX['Si']))]; near = np.linalg.norm(P - me, axis=1) < 2.0; E, P = E[near], P[near]; MARKS[:] = [(p[0], p[1], matter.EL[e]) for e, p in zip(E, P - me) if np.linalg.norm(p) < 1.7]; a = dense.project(E, P - me, f, w, h, eye=30); a = np.log1p(a / 1.0); yield f * 1e-10, 'drawn: density of electrons, computed', 'one silicon and the four oxygens that hold it, cut free of the rest', ink(a, np.percentile(a, 99.7))
    f = 1.1; a = dense.project(E, P - me, f, w, h, only=('Si', 'O')); a = np.log(a / a.min()); yield f * 1e-10, 'drawn: density of electrons, computed', "inside the silicon: its two inmost electrons keep within 10 pm", ink(a)
    f = 17.; a = dense.nucleus('Si', f, w, h); yield f * 1e-15, 'drawn: charge, as measured by scattered electrons', 'the nucleus of silicon-28; between here and the last picture, nothing new', ink(a)
if __name__ == '__main__':
    out = sys.argv[1]; w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (400, 300); q = float(sys.argv[4]) if len(sys.argv) > 4 else .25; os.makedirs(out, exist_ok=True); L = [label.label(a, f, t, s) for f, t, s, a in stages(w, h, q, out)]; label.names(L[9], MARKS, 9.); label.grid(L, 4).save(out + '/ladder-quartz.png')
