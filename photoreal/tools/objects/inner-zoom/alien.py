"""The alien ladder: the hide of a Kiln, an imagined silicone creature of cloud/other-life (imaginedLife, off by default). It burns silicon-rich gas at its pores and draws the melted silica out as tubes. The chemistry row is that branch's; what its cells look like is OURS and follows from it: the body's liquid is an oil, so its cells are a foam of watery-less drops walled in rubber, stiffened by glass, and all of it ends in silicon, oxygen and methyl. alien.py <out> [w h] [quality]"""
import hashlib, math, os, subprocess, sys
import numpy as np
import dense, label, matter
from scope import *
from quartz import ink
sys.path.insert(0, os.path.join(dense.HERE, 'draw')); import look
SEED = 41
def plane(field, W, H): return np.meshgrid((np.arange(W) + .5 - W / 2) * field / W, (H / 2 - np.arange(H) - .5) * field / W)
def hide(field, w, h, spp, tilt, ap, up, tmp='/tmp', key=.17):
    f = os.path.join(tmp, 'a-%s.f' % hashlib.md5(repr((field, w, h, spp, tilt, ap, up, 3)).encode()).hexdigest()[:12])
    if not os.path.exists(f): subprocess.run([os.path.join(dense.HERE, 'draw', 'bin', 'hide'), f] + [str(v) for v in (w, h, field, spp, tilt, ap, up)], check=True)
    return look.film(look.clean(look.load(f)), key)
def soot(x, y, px, R0, seed, share=.6):
    """Smoke of burnt silicon: round glass beads that froze as they touched, laid in heaps; three sizes over one another."""
    h = np.zeros_like(x)
    for k, (R, sh) in enumerate(((R0, share), (R0 * .55, share), (R0 * .30, share * .9))):
        if R < px * .7: continue
        for l in range(2):
            d1, d2, I, J, vx, vy = cells(x / (R * 2.1) + .37 * l, y / (R * 2.1) + .61 * l, seed + 7 * k + 3 * l, .45); r = R * (.34 + .23 * vhash(I, J, seed + 50 + k + l)); on = vhash(I, J, seed + 60 + k + l) < sh * (.6 + .8 * (fbm(x / (R0 * 14), y / (R0 * 14), seed + 70, 2) > -.1)); d = d1 * R * 2.1; h = np.maximum(h, np.where(on & (d < r), h * .55 + r * .7 + np.sqrt(np.maximum(r * r - d * d, 0)), 0))
    return h
def glass_skin(field, W, H, at=(0., 0.), per=130):
    """The outside of a tube, one height at every size: ridges along the pull, a crack that ran and stopped, beads of smoke of three sizes stuck on and on one another."""
    x, y = plane(field, W, H); x, y = x + at[0], y + at[1]; px = field / W; a = .42; u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); h = -v * v / 2600 + .9 * fbm(u / 160, v / 7, 501, 5, px / 7) + .35 * fbm(u / 60, v / 2.2, 503, 4, px / 2.2); c = v - 34 - 9 * fbm(u / 40, np.zeros_like(u), 505, 4); h = h - 9 * np.exp(-(c / (1.1 + .4 * px)) ** 2) * (u < 70) - .5 * soft(0, 40, c) * (u < 70)
    thick = soft(-.35, .35, fbm(x / 22, y / 22, 509, 3)); h = h + soot(x, y, px, 2.4, 507, .22) + soot(x, y, px, .62, 517, .85) * thick + (.6 * soot(x, y, px, .13, 537, .95) + .010 * fbm(x / .05, y / .05, 539, 3, px / .05) if px < .06 else 0); return relief(h, px, per, 3, deep=1.15)
def foam(x, y, size, seed):
    wx = x + .16 * size * fbm(x / size / 1.3, y / size / 1.3, seed + 9, 3); wy = y + .16 * size * fbm(x / size / 1.3, y / size / 1.3, seed + 19, 3); d1, d2, I, J, vx, vy = cells(wx / size, wy / size, seed, .8); return (d2 - d1) * size * .5, I, J, vx * size, vy * size
CELL = 11.   # um, one size for every picture
ORG = np.array([.40, .66, .95]) * .5
def slice_light(field, W, H):
    """A slice of living hide 8 um thick between crossed polarisers: rubber under strain and the glass needles in its walls turn the light; the oil does not."""
    x, y = plane(field, W, H); px = field / W; e, I, J, vx, vy = foam(x, y, CELL, 551); wall = soft(1.2, .6, e); gy, gx = np.gradient(blur(e, 1.2 / px)); an = np.arctan2(gy, gx); ret = 150 * wall * (1 + .4 * fbm(x / 2.4, y / 2.4, 553, 3)) + 6; need = np.zeros_like(x); na = np.zeros_like(x)
    for i in range(int(420 * (field / 85) ** 2)):
        cx, cy = (u01(SEED, 1, i, 1) - .5) * field, (u01(SEED, 1, i, 2) - .5) * field * H / W; iy, ix = min(H - 1, max(0, int(H / 2 - cy / px))), min(W - 1, int(W / 2 + cx / px)); t = an[iy, ix] + 1.57 + .35 * (u01(SEED, 1, i, 3) - .5)
        if wall[iy, ix] < .3: continue
        L = 2 + 3.6 * u01(SEED, 1, i, 4); u, v = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), (y - cy) * math.cos(t) - (x - cx) * math.sin(t); r = .42 * np.clip(1 - (np.abs(u) / L) ** 2, 0, 1); k = np.abs(v) < r; need[k] = 1; na[k] = t
    R = np.where(need > 0, 7., ret)      # glass has no axis: it stays dark but for a breath of strain
    an = np.where(need > 0, na, an); lam = np.array([610., 550., 465.]); I_ = np.sin(2 * (an - .5))[..., None] ** 2 * np.sin(math.pi * R[..., None] / lam) ** 2; core = np.exp(-((np.hypot(vx + .4, vy + .2) / (1.75 + .2 * vhash(I, J, 557))) ** 6)); fl = .5 + .5 * fbm(x / 1.2, y / 1.2, 559, 4, px / 2.4); base = np.exp(-(.35 * wall + .9 * core)[..., None] * ORG) * .075; st = core * (np.sin((vx * np.cos(6 * vhash(I, J, 561)) + vy * np.sin(6 * vhash(I, J, 561))) * 4.6) ** 2) * .42; a = base * (.7 + .5 * fl[..., None]) + I_ * np.array([1., .93, .80]) * .95 + st[..., None] * np.array([.95, .55, .22]); out = np.stack([blur(a[..., b], .21 * l / .9 / px) for b, l in enumerate(LAM)], -1); return np.clip(counts(1 - np.exp(-1.7 * out), 420, 5), 0, 1) ** .72
def _middle():
    z = np.zeros((1, 1)); a, b = 0., 0.
    for _ in range(30): v = foam(z + a, z + b, CELL, 571); a -= .5 * v[3][0, 0]; b -= .5 * v[4][0, 0]
    return a, b
def section(field, W, H, seed=6):
    """A cell in thin section. Its book: sheets of ladder-like silicon chains, wound like a scroll, 2.2 nm a leaf in books of 60 (OURS). Drops of what will not mix with oil are the workshops. No stain needed: silicon stops electrons better than carbon does."""
    x, y = plane(field, W, H); px = field / W; ax, ay = _middle(); e, I, J, vx, vy = foam(x + ax + .80, y + ay + .45, CELL, 571); wall = soft(.95, .80, e); a = np.full_like(x, .20) + .04 * fbm(x / .12, y / .12, 573, 5, px / .12); a = a + wall * (.30 + .10 * fbm(x / .06, y / .06, 575, 4, px / .06)); a += .35 * np.exp(-((e - .83) / max(.022, px * .7)) ** 2) + .28 * np.exp(-((e - .74) / max(.012, px * .6)) ** 2) * min(1, .012 / px * 1.4)
    r = np.hypot(vx * 1. + .4, (vy + .2) * 1.15); th = np.arctan2(vy + .2, vx + .4); q = r + .09 * fbm(np.cos(th) * 1.5, np.sin(th) * 1.5 + 3, 577, 3); sc = q / .135 - th / (2 * math.pi); core = soft(1.75, 1.70, q) * soft(.25, .3, q); leaf = .5 + .5 * np.cos(2 * math.pi * sc); a = a * (1 - core) + core * (.24 + .44 * leaf ** .8 + .10 * (px < .004) * np.cos(2 * math.pi * sc * 12))
    out = (e > 1.0) & (q > 1.85); d1, d2, K, L, wx, wy = cells(x / .92, y / .92, 581, .40); R = .10 + .17 * vhash(K, L, 583); d = d1 * .92; on = (vhash(K, L, 585) < .55) & (np.hypot(vx + .4 - wx * .92, (vy + .2 - wy * .92) * 1.15) > 1.98 + R) & (e > .95); a = np.where(on & (d < R), .10 + .16 * soft(.35, .1, cells(x / .05, y / .05, 587)[0]) + .02 * fbm(x / .02, y / .02, 589, 3, px / .02), a); a += on * .42 * np.exp(-((d - R) / max(.010, px * .6)) ** 2) * min(1, .010 / px * 1.5); g1, *_ = cells(x / .17, y / .17, 591); a += out * ~on * .28 * soft(.20, .10, g1)
    for i in range(26):
        cx, cy = (u01(SEED, 3, i, 1) - .5) * 16, (u01(SEED, 3, i, 2) - .5) * 12; R = .10 + .22 * u01(SEED, 3, i, 3); d = np.hypot((x - cx), (y - cy) * (1 + .5 * u01(SEED, 3, i, 4))); k = soft(R + px, R - px, d) * wall; a = a * (1 - k) + k * .95
    t = counts(np.exp(-1.35 * blur(a, .0015 / px)), 420, seed); return np.clip((t - .24) / (.86 - .24), 0, 1)[..., None] * np.array([1., 1., .985])
def leaves(field_nm, W, H, seed=8):
    """The edge of the scroll at full resolution: leaves 2.2 nm apart, in books; rungs of the ladder as a finer beat along them, with faults."""
    x, y = plane(field_nm, W, H); px = field_nm / W; Y = y + 26 * np.sin(x / 210. + .4) + 2.2 * .5 * soft(-4, 4, x - 24 - .3 * y) ; n = np.floor(Y / 2.2); u = Y / 2.2 - n; bk = np.floor((n + 7) / 24); m = (n + 7) - bk * 24; gap = m > 21; f = np.exp(-((u - .5) / .17) ** 2) * ~gap; f = f * (1 + .55 * np.cos(2 * math.pi * (x + 6 * vhash(n, n * 0, 601)) / .78) * (px < .3)); f *= (lattice_noise(x / 14, n, 603) > -.72); f += gap * .35 * np.abs(fbm(x / 1.6, y / 1.6, 605, 3, px / 1.6)); f += .30 * fbm(x / 5, y / 5, 607, 3); img = np.fft.rfft2(f - f.mean()); ky, kx = np.fft.fftfreq(H, px)[:, None], np.fft.rfftfreq(W, px)[None]; k2 = kx * kx + ky * ky; img = np.fft.irfft2(img * np.sin(math.pi * .00197 * 420 * k2 + .10) * np.exp(-k2 * .16), f.shape); img = 1 - .16 * img / img.std(); img = blur(counts(img, 40 * px * px * 40 + 6, seed), .16 / px); return np.clip(.5 + (img - img.mean()) / img.std() * .18, 0, 1)[..., None] * np.ones(3)
def stages(w, h, q=1., tmp='/tmp'):
    yield .11, 'light, camera', 'the back of a Kiln at dusk: it draws its waste out as glass', hide(110000, w, h, max(4, int(110 * q)), 57, 500, 5, tmp, .11)
    yield .015, 'light, macro lens', 'one pore, lined with its own glass against the heat', hide(15000, w, h, max(4, int(260 * q)), 46, 160, 1.6, tmp, .15)
    yield 230e-6, 'electrons, scanning (SEM)', 'the skin of the glass: lines of the pull, a crack that stopped', glass_skin(230., w, h, (-14., 8.))
    yield 17e-6, 'electrons, scanning (SEM)', 'smoke of burnt silicon, frozen as beads of silica', glass_skin(17., w, h, (-14., 8.))
    yield 85e-6, 'light microscope, crossed polarisers', 'under the pore: living foam. Strained rubber glows; needles of glass stay dark', slice_light(85., w, h)
    yield 13e-6, 'electrons, through a thin slice (TEM)', 'one cell: a scroll where ours has a nucleus', section(13., w, h)
    yield 1.6e-6, 'electrons, through a thin slice (TEM)', 'the scroll: each band is a book of sixty leaves', section(1.6, w, h)
    yield 60e-9, 'electrons, through ice (cryo-EM)', 'each leaf a sheet of silicon ladders, 2.2 nm apart', leaves(60., w, h)
    f = 21.; E, P = matter.siloxane((30, 26, 9), chains=7); a = np.log1p(dense.project(E, P, f, w, h, eye=34, fade=.05) / .5); yield f * 1e-10, 'drawn: density of electrons, computed', 'the oil round the leaves: silicon, oxygen, silicon, with methyls', ink(a, np.percentile(a, 99.8))
    si = P[E == matter.IX['Si']]; c = si[np.argmin(np.sum(si ** 2, 1))]; o = P[E == matter.IX['O']]; o = o[np.argsort(np.linalg.norm(o - c, axis=1))[:2]] - c; e1 = o[0] + o[1]; e1 /= np.linalg.norm(e1); e2 = o[0] - o[1]; e2 -= e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); M = np.array([e2, e1, np.cross(e2, e1)]); Q = (P - c) @ M.T; k = np.linalg.norm(Q, axis=1) < 3.2; f = 6.; a = np.log1p(dense.project(E[k], Q[k], f, w, h, eye=26) / .6); yield f * 1e-10, 'drawn: density of electrons, computed', 'one silicon: two oxygens (up), two carbons, one behind the other', ink(a, np.percentile(a, 99.85))
    f = .9; a = dense.project(E[k], Q[k], f, w, h); a = np.log(a / a.min()); yield f * 1e-10, 'drawn: density of electrons, computed', 'inside the silicon: the same atom as in sand', ink(a)
    f = 17.; a = dense.nucleus('Si', f, w, h); yield f * 1e-15, 'drawn: charge, as measured by scattered electrons', 'and the same nucleus', ink(a)
if __name__ == '__main__':
    out = sys.argv[1]; w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (400, 300); q = float(sys.argv[4]) if len(sys.argv) > 4 else .1; os.makedirs(out, exist_ok=True); L = [label.label(a, f, t, s) for f, t, s, a in stages(w, h, q, out)]; label.grid(L, 4).save(out + '/ladder-alien.png')
