"""One unbroken way in: a hand's breadth of sand to the nucleus of one silicon atom in one grain. Keys are drawn at every half step of two in size, always looking down the same line at the same place; a frame is the key just wider, enlarged, going over into the key just narrower. That is also how the engine does it: levels blend by size on screen.
clip.py keys <folder> <from> <to>: draws keys numbered from..to; clip.py film <folder> <out.mp4>."""
import json, math, os, subprocess, sys
import numpy as np
import dense, label, matter
from quartz import *
from PIL import Image
W, H, FPS = 1600, 900, 24; STEP = 2 ** .5; F0 = .12; LAST = 2.0e-14; N = int(math.ceil(math.log(F0 / LAST) / math.log(STEP))) + 1
field = lambda k: F0 / STEP ** k
def blendw(L, down): w = .8 if 1e-7 < down < 1e-5 else .44; return float(np.clip((L - (math.log10(down) - w / 2)) / w, 0, 1))
def me(info, z0): E, P = atoms(info, 14, 8, None, 3., z0); si = np.nonzero(E == matter.IX['Si'])[0]; return si, E, P
_c = {}
def place(tmp):
    """The skin near the summit, and the atom we go to: the silicon nearest the line of sight under the first sheet."""
    if not _c:
        z, i = run(.06, 'height', 480, 480, 1, tmp=tmp); zz = z[..., 0] * 10; z0 = float(zz[240, 240]); zz = zz - z0
        def skin(x, y): c, r = np.clip(((x / 600 + .5) * 480).astype(int), 0, 479), np.clip(((.5 - y / 600) * 480).astype(int), 0, 479); return zz[r, c]
        E, P = atoms(i, 12, 9, skin, 3., z0); s = P[E == matter.IX['Si']]; s = s[s[:, 2] < s[:, 2].max() - .5]; a = s[np.argmin(np.hypot(s[:, 0], s[:, 1]) + .05 * np.abs(s[:, 2]))]; _c.update(i=i, z0=z0, skin=skin, a=a)
    return _c
def light(k, tmp):
    """Traced at 1040 across and enlarged: rays are the dear part of the whole film."""
    f = field(k) * 1e6; spp = 9 if f > 3e4 else 11 if f > 3e3 else 14; a, _ = run(f, 'light', 1040, 585, spp, 0., f * .02 if f < 2e4 else 0., tmp, film=True); a = look.film(look.clean(look.clean(a)), .15); return np.stack([np.asarray(Image.fromarray(a[..., c].astype(np.float32)).resize((W, H), Image.LANCZOS), float) for c in range(3)], -1)
def sem(k, tmp): f = field(k) * 1e6; a, _ = run(f, 'sem', W, H, 1 if f > 30 else 2 if f > 3 else 4, tmp=tmp); return beam(a, f, 130, 1)
def probe(k, tmp):
    f = field(k) * 1e6; nm = f * 1e3; near = float(np.clip((math.log10(60) - math.log10(nm)) / .5, 0, 1)); out = 0
    if near < 1: z, i = run(f, 'height', W, H, 1, tmp=tmp); z = sheets(dense.blur(z[..., 0], 1), i); z = dense.blur(z, max(.6, .8 / (nm / W))); out = scale01(trace(z, .015, k, .3)) * (1 - near)
    if near > 0: c = place(tmp); A = nm * 10; E, P = atoms(c['i'], A, 7.5, c['skin'], 6., c['z0']); z = probe_atoms(E, P - [c['a'][0], c['a'][1], 0], A, W, H); out = out + near * scale01(trace(z, .035, k, .12))
    return warm(out)
def drawn(k, tmp):
    """Charge along the line of sight: electrons by a logarithm whose span follows the picture, and the nucleus in the middle by its own measure."""
    c = place(tmp); A = field(k) * 1e10; r = max(A, 1.5); E, P = atoms(c['i'], min(r, 80), 8, c['skin'], 4., c['z0']); P = P - np.array([c['a'][0], c['a'][1], 0]); eye = 30 if A > 4 else 0; fade = .42 * min(1, A / 7); m = P - np.array([0, 0, c['a'][2]]); a = dense.project(E, P if eye else m, A, W, H, eye=eye, fade=fade)
    if A > .4: t = np.log1p(a / 1.2); top = np.percentile(t, 99.75); s = ink(t, top); return s if A > 3 else s * (1 - (w := float(np.clip((3 - A) / 2.6, 0, 1)))) + w * deepink(a)
    # the nucleus: a dot of its own light until it is wider than a pixel, then its measured charge; the even mist of electrons sinks behind it
    fm = A * 1e5; e = deepink(a); on = float(np.clip((math.log10(14) - math.log10(A * 100)) / .9, 0, 1)); on = on * on * (3 - 2 * on); px = fm / W
    if on <= 0: return e
    if px > 1.2: x, y = np.arange(W) + .5 - W / 2, H / 2 - np.arange(H) - .5; g = math.hypot(1.7 / px, 1.5); n = np.exp(-(x[None] ** 2 + y[:, None] ** 2) / (2 * g * g))
    else: n = dense.nucleus('Si', fm, W, H); n = n / n.max()
    sink = 1 - .72 * float(np.clip((math.log10(1.4e4) - math.log10(fm)) / 1.5, 0, 1)); return np.maximum(deepink(a, sink), ink(n, 1.) * on)
def deepink(a, sink=1.): lo = np.percentile(a, .5); t = np.log(np.maximum(a, lo) / lo); hi = max(t.max(), .06); return ink(t / hi * min(1, .82 + .4 * hi) * sink, 1.)
STAGES = [(light, 5.5e-4, 'light, camera'), (sem, 2.2e-6, 'electrons, scanning (SEM)'), (probe, 2.2e-9, 'probe (AFM), height in false colour'), (drawn, 0, 'drawn: density of charge, computed')]
def weights(f):
    L, left, out = math.log10(f), 1., []
    for i, (s, down, _) in enumerate(STAGES): b = blendw(L, down) if down else 1.; w = left * b * b * (3 - 2 * b); out.append(w); left -= w
    return out
def key(k, tmp):
    o = os.path.join(tmp, 'key%03d.npy' % k)
    if os.path.exists(o): return
    a = 0.; w = weights(field(k))
    for (s, _, _), q in zip(STAGES, w):
        if q > .004: a = a + q * s(k, tmp)
    np.save(o, (np.clip(a, 0, 1) * 65535).astype(np.uint16)); print('key', k, label.size(field(k)), [round(q, 2) for q in w], flush=True)
def frames(tmp, secs, w, h):
    """Picture and field of every frame. Equal time for each doubling, a little quicker through the empty stretch between shells and nucleus."""
    M = {}
    def get(k):
        if k not in M:
            for q in [q for q in M if q < k - 1]: del M[q]
            M[k] = Image.fromarray((np.load(os.path.join(tmp, 'key%03d.npy' % k)) >> 8).astype(np.uint8))
        return M[k]
    T = int(secs * FPS); tot = N - 1.001; d0, d1 = math.log(F0 / 3e-12) / math.log(STEP), math.log(F0 / 4e-14) / math.log(STEP); r = .45; long_ = d0 + (d1 - d0) * r + tot - d1
    for t in range(-14, T + 30):
        u = min(max(t / T, 0), 1); u = u * u * (3 - 2 * u) * .25 + u * .75; s = u * long_; x = s if s < d0 else d0 + (s - d0) / r if s < d0 + (d1 - d0) * r else d1 + s - d0 - (d1 - d0) * r; k = min(int(x), N - 2); v = x - k; z = STEP ** v; cw, ch = W / z, H / z
        a = np.asarray(get(k).resize((w, h), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)), float).copy(); q = z / STEP; nw, nh = int(round(w * q)), int(round(h * q)); inner = np.asarray(get(k + 1).resize((nw, nh), Image.LANCZOS), float); X, Y = (w - nw) // 2, (h - nh) // 2
        # the two keys are brought to one tone, going from the wider one's to the narrower one's as the narrower fills the picture; then the join cannot be seen
        o = a[Y:Y + nh, X:X + nw]; mo, mi = o.mean((0, 1)), inner.mean((0, 1)); so, si = o.std((0, 1)) + 1.5, inner.std((0, 1)) + 1.5; e = np.clip(v, 0, 1); e = e * e * (3 - 2 * e); mt, st = mo + (mi - mo) * e, so ** (1 - e) * si ** e; a = (a - mo) * np.clip(st / so, .4, 2.5) + mt; inner = (inner - mi) * np.clip(st / si, .4, 2.5) + mt
        edge = np.minimum(np.minimum(np.arange(nw), nw - 1 - np.arange(nw))[None] / (.30 * nw), np.minimum(np.arange(nh), nh - 1 - np.arange(nh))[:, None] / (.30 * nh)); m = np.clip(edge, 0, 1); m = m * m * (3 - 2 * m); g = np.clip((v - .78) / .20, 0, 1); m = (m + (1 - m) * g * g * (3 - 2 * g)) * np.clip(v / .55, 0, 1); a[Y:Y + nh, X:X + nw] = a[Y:Y + nh, X:X + nw] * (1 - m[..., None]) + inner * m[..., None]; yield a, F0 / STEP ** x
def film(tmp, out, secs=24., w=1280, h=720):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for a, f in frames(tmp, secs, w, h): p.stdin.write(np.asarray(label.label(a / 255, f, ' > '.join(STAGES[i][2] for i, q in enumerate(weights(f)) if q > .06), label.size(f) + ' across', 22)).tobytes())
    p.stdin.close(); p.wait()
def jumps(tmp, secs=24., w=320, h=180):
    """Every frame against the one before, moved by the known zoom. Prints the middle and the worst change of brightness (share of full), and where."""
    last = None; D = []
    for a, f in frames(tmp, secs, w, h):
        if last is not None and f < last[1]: z = last[1] / f; cw, ch = w / z, h / z; b = np.asarray(Image.fromarray(np.uint8(np.clip(last[0], 0, 255))).resize((w, h), Image.BICUBIC, box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)), float); c = lambda q: dense.blur(q.mean(-1), 2) / 255; d = np.abs(c(a) - c(b)); D.append((float(d.mean()), f))
        last = (a, f)
    v = np.array([d for d, _ in D]); o = np.argsort(-v)[:6]; print('middle %.4f, worst %.4f; worst places:' % (np.median(v), v.max()), ', '.join('%s %.4f' % (label.size(D[i][1]), v[i]) for i in o)); return v
if __name__ == '__main__':
    if sys.argv[1] == 'keys':
        os.makedirs(sys.argv[2], exist_ok=True)
        for k in range(int(sys.argv[3]), min(int(sys.argv[4]), N - 1) + 1): key(k, sys.argv[2])
    elif sys.argv[1] == 'jumps': jumps(sys.argv[2])
    else: film(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 24.)
