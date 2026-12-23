"""Is an odd look the bending, the background or the plotting? Checks of the backgrounds of cloud/lensing-system.
  python3 background.py            numbers to results/background.json"""
import json, math
import numpy as np
from numba import njit, prange
import cases as K, ours as O, skies as S, truth as T
import points as R, scene as C, storedsky as Z
P = O.P; OUT = {}


def say(k, **v): OUT[k] = {a: (b if isinstance(b, str) else float(b)) for a, b in v.items()}; print('%-62s' % k, '  '.join('%s %s' % (a, b if isinstance(b, str) else '%.4g' % b) for a, b in OUT[k].items()), flush=True)


@njit(parallel=True, cache=True)
def coded(N, border):
    """A stored sky whose light IS its direction (shifted positive): a lookup then shows its own pointing error."""
    M = N + 2 * border; o = np.zeros((6, M, M, 7), np.float32)
    for f in prange(6):
        for j in range(M):
            for i in range(M):
                d = Z.face_dir(f, math.tan((2 * (i - border + .5) / N - 1) * math.pi / 4), math.tan((2 * (j - border + .5) / N - 1) * math.pi / 4))
                for c in range(3): o[f, j, i, c] = 2 + d[c]
    return o


@njit(parallel=True, cache=True)
def ask(m, N, border, D):
    o = np.empty((len(D), 3))
    for i in prange(len(D)):
        t = np.empty(7); Z.fetch(m, N, border, D[i], t)
        for c in range(3): o[i, c] = t[c] - 2
    return o


@njit(parallel=True, cache=True)
def far(D, seed):
    o = np.empty((len(D), 3))
    for i in prange(len(D)): C.far_sky(D[i], 1.0, seed, o[i])
    return o


def stored():
    rng = np.random.default_rng(0); d = rng.normal(size=(400000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.sort(np.abs(d), 1); near = a[:, 1] / a[:, 2]; N = 1024; tex = math.pi / 2 / N / S.PIX; m = coded(N, 4)
    for lv in range(5):
        e = S.angle(ask(m, N, 4, d), d) / S.PIX; ed = near > 1 - 2 / N; say('stored sky, level %d (texel %.1f px): pointing error, px' % (lv, tex * 2 ** lv), inside=np.percentile(e[~ed], 99.9), at_face_edges=np.percentile(e[ed], 99.9) if ed.any() else 0, at_corners=e[a[:, 0] / a[:, 2] > 1 - 4 / N].max(initial=0)); m = Z.downsample(m, N, 4); N //= 2


def galaxies():
    """The hashed far galaxies restart on every cube face: is one cut in half at the join, and are they the same size everywhere?"""
    rng = np.random.default_rng(1); n = 200000; h = 1e-5; v = rng.uniform(-1, 1, n)
    def pair(u): f = lambda s: np.stack([np.ones(n), np.full(n, u + s), v], 1); a, b = f(-h), f(h); return [far(x / np.linalg.norm(x, axis=1)[:, None], 3)[:, 1] for x in (a, b)]
    for nm, u in (('across a cube edge', 1.0), ('across a line inside a face', .413)): a, b = pair(u); k = np.maximum(a, b) > 1e-3; say('far galaxies: brightness jump %s' % nm, share_of_light_that_jumps=np.abs(a - b).sum() / max(np.maximum(a, b).sum(), 1e-9), lit_places_with_a_jump=(np.abs(a - b) > .2 * np.maximum(a, b))[k].sum() / max(k.sum(), 1))
    d = rng.normal(size=(1500000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; b = far(d, 3)[:, 1]; w = np.abs(d).max(1); q = [b[(w > lo) & (w <= hi)].mean() for lo, hi in ((.97, 1.01), (.577, .65))]; say('far galaxies: cells are flat on the cube', width_at_corner_over_centre=1 / math.sqrt(3), light_at_corner_over_centre=q[1] / q[0])


def second_images():
    """The star sheets use a mesh of 12 px. Which faint second images does it lose?"""
    for r0, fov in ((150., 60.), (1500., 60.)):
        w, h = 1200, 750; eye = np.array([O.rho_of(r0), 0, 0]); p = 2 * math.tan(math.radians(fov) / 2) / w; cam = (eye, np.stack([[0, 1., 0], [0, 0, 1.], [-1., 0, 0]]), p, w, h); L, Te = O.one_hole().arrays(); rng = np.random.default_rng(2); n = 300; be = np.radians(np.sqrt(rng.random(n)) * 28); az = rng.random(n) * 6.2832; st = np.zeros((n, 6)); st[:, 0] = -np.cos(be); st[:, 1] = np.sin(be) * np.cos(az); st[:, 2] = np.sin(be) * np.sin(az); st[:, :3] *= 1e9; st[:, 3] = 1
        for step in (12, 4):
            M = R.mesh(*cam, step, L, Te, P.FAST, 24.); im, c = R.solve(*cam, M, L, Te, P.FAST, st, 8); lost = [0, 0]; tot = 0; bright = 0.
            for i in range(n):
                q = K.point_images(r0, 1e9, be[i]); tot += 1
                for k, (ps, g, par) in enumerate(q[:2]):
                    u = np.array([math.cos(ps), math.sin(ps) * math.cos(az[i]), math.sin(ps) * math.sin(az[i])]); x, y = w / 2 + u[1] / u[0] / p, h / 2 - u[2] / u[0] / p
                    if not (0 < x < w and 0 < y < h): continue
                    if not c[i] or np.hypot(im[i, :c[i], 0] - x, im[i, :c[i], 1] - y).min() > .5:
                        lost[k] += 1
                        if k: bright = max(bright, g / q[0][1])
            say('stars from %g: mesh %d px, images lost of %d stars' % (r0, step, tot), first=lost[0], second=lost[1], brightest_lost_second_over_first=bright)


def dark_ring():
    """Sheets 01, 04 and 08 of cloud/lensing-system-images: a finite galaxy behind the hole leaves a dark band outside the shadow, because
    light there comes from the empty sky beside and behind the camera. Its outer edge is easily taken for the shadow."""
    for r0 in (13.02, 41., 61., 151.):
        sh = T.shadow_static(r0); q = np.linspace(sh * 1.0001, min(sh * 6, 1.4), 40000); A = np.pi - T.sweep(T.impact(r0, q), r0, True); inner = q[A < -math.radians(60)]; say('dark band, camera at %g' % r0, shadow_deg=math.degrees(sh), galaxy_ends_at_deg=math.degrees(inner.max()), apparent_over_true=inner.max() / sh)


if __name__ == '__main__': stored(); galaxies(); second_images(); dark_ring(); json.dump(OUT, open('results/background.json', 'w'), indent=1)
