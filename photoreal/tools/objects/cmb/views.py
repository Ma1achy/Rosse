"""The picture sheets. python views.py <name> [out dir]; names at the bottom."""
from __future__ import annotations
import os
import subprocess
import sys
import numpy as np
from numba import njit, prange
import background as bg
import boltzmann as bz
import eye
import layer as L
import sheets as sh
import sphere as sp

OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
AXIS = (1, 0.3, 0.2)
LUM = np.array([0.2126, 0.7152, 0.0722])
INK, DIM = (0.95, 0.94, 0.90), (0.68, 0.67, 0.63)


def baked(name, *a):
    p = sh.C(f"bake_{name}.npz")
    if not os.path.exists(p):
        np.savez(p, **L.bake(AXIS, *a))
    d = np.load(p)
    return {k: d[k][()] for k in d}


def near():
    return baked("near", (480, 290), 4, 4, range(0, 8))


def mid():
    return baked("mid", (800, 470), 5, 5, range(0, 8))


def deck():
    return baked("deck", (2100, 1750), 8, 6, range(0, 7))


def bake_for(d):
    """Finer pages as the wall nears: cells of 9, 5 and 4 Mpc."""
    return far() if d > 1300 else mid() if d > 650 else near()


def far():
    return baked("far", (2100, 1200), 8, 7, range(0, 7))


def tcam(d):
    return bg.T0 * (1 + float(bg.z_at_chi(L.RS - d)))


def exposure(d, skim=None):
    """Mid-tone set by the camera: it lets the picture brighten only as the plasma closes in."""
    if skim:
        return 0.5
    return 0.50 + 0.65 * np.clip((25 - d) / 75, 0, 1)


def shot(d, w, h, contrast=0.115, gain=None, fov=60.0, **k):
    """Developed view, linear view, camera redshift, gain."""
    im, aux, zc, g = L.view(deck() if k.get("skim") else bake_for(d), d, w, h, fov, gain=gain or 1.0,
                            contrast=None if gain else contrast, matched=k.pop("matched", None) or max(2700.0, tcam(d)),
                            step=4.0 if d > 650 else 2.5 if d > 60 else 1.0, **k)
    med = np.median(im @ LUM)
    return eye.film(eye.glare(im, share=0.12), exposure(d, k.get("skim")) / med), im, zc, g


def home_view(w, h, d=None, contrast=0.115, fov=60.0, gain=None):
    """The same wall read from the all-sky map: how it looks from far off."""
    cam = np.array([0, 0, L.RS - (L.RS if d is None else d)])
    r = L.rays(w, h, fov)
    b = r @ cam
    s = -b + np.sqrt(b * b - cam @ cam + L.RS**2)
    p = (cam + r * s[:, None]) @ L.frame_for(AXIS)
    m = sh.full_temperature(lensed=False)
    t = sh.lookup(m, (p / np.linalg.norm(p, axis=1)[:, None]).reshape(h, w, 3)) / sh.UK
    g = gain or contrast / t.std()
    im = eye.rgb_map(2700.0 * (1 + g * (t - 0)))
    return eye.film(eye.glare(im, share=0.12), 0.50 / np.median(im @ LUM)), im, g


def distance_text(d):
    if d == 0:
        return "the middle of the layer"
    a = abs(d)
    q = f"{a / 1000:.1f} Gpc" if a >= 950 else f"{a:.0f} Mpc"
    return q + (" to go" if d > 0 else " past the middle")


def approach():
    """Nine stops on the way to the layer, with the honest colour under each."""
    w, h, bar = 800, 450, 64
    tiles = []
    for d in (None, 2400, 1200, 600, 300, 120, 45, 0, -45):
        if d is None:
            im, _, g = home_view(w, h)
            z, t, name = 0.0, bg.T0, "from home, 13.9 Gpc"
        else:
            im, _, z, g = shot(d, w, h, quality="reference" if d < 200 else "default")
            t, name = tcam(d), distance_text(d)
        y = float(eye.luminance(t)[0]) if t > 300 else 0.0
        c = eye.rgb(t)[0] if t > 300 else np.zeros(3)
        # one fixed exposure for every strip: middle grey at 1e6 cd/m^2
        strip = np.broadcast_to(eye.film(c[None, None], 0.45 / 1e6), (bar, w, 3))
        im = np.concatenate([im, strip, np.zeros((6, w, 3))], 0)
        truth = "no light the eye can see" if y < 3e-6 else f"{y:,.0f} cd/m2" if y < 1e4 else f"{y / 1e6:.3g} million cd/m2"
        ink = [(0.1, 0.09, 0.08) if im[a:b, 16:330].mean() > 0.62 else INK for a, b in ((14, 70), (h + 16, h + 44))]
        im = eye.label(im, [(16, 14, name, 26, ink[0], "la"),
                            (16, 46, f"sky {t:,.0f} K,  ripples x {g:,.0f}" if t > 10 else f"sky 2.7 K,  ripples x {g:,.0f}", 18, ink[0], "la"),
                            (16, h + 20, f"by eye: {truth}", 20, ink[1], "la")])
        tiles.append(np.concatenate([im, np.zeros((im.shape[0], 6, 3))], 1))
    eye.save(f"{OUT}/approach.png", np.concatenate([np.concatenate(tiles[i:i + 3], 1) for i in (0, 3, 6)]))


def heroes(only=-1):
    for i_, (n, d, k) in enumerate((("wall-1200", 1200, {}), ("wall-300", 300, {}), ("wall-110", 110, dict(contrast=0.10)),
                    ("inside", 12, dict(yaw=0.2, pitch=0.1, fov=85.0, contrast=0.08)),
                    ("skim", 270, dict(skim=np.radians(76), xy=(-1900.0, 0.0), fov=54.0, contrast=0.105, matched=2500.0, quality="default")))):
        if only not in (-1, i_):
            continue
        im, lin, z, g = shot(d, 1920, 1080, **k)
        eye.save(f"{OUT}/{n}.png", im)
        np.save(sh.C(f"linear_{n}.npy"), lin.astype(np.float32))
        print(n, "z", round(z, 1), "gain", round(g), flush=True)


def truth():
    """The same view at four gains, first the real one."""
    t = []
    for g in (1, 100, 700, 3000):
        im, _, _, _ = shot(300, 960, 540, gain=g)
        n = "as it is" if g == 1 else f"ripples x {g}"
        t.append(eye.label(im, [(20, 18, n, 30, INK, "la")]))
    eye.save(f"{OUT}/true-contrast.png", np.concatenate([np.concatenate(t[:2], 1), np.concatenate(t[2:], 1)]))


def quality():
    """Reference, default and cheap marches, and their differences raised 30 times."""
    ref, row = None, []
    for q in ("reference", "default", "cheap"):
        im, lin, _, _ = shot(300, 960, 540, gain=4000.0, quality=q)
        ref = im if ref is None else ref
        df = np.clip(0.5 + 30 * (im - ref), 0, 1)
        e = 100 * np.abs(im - ref).mean()
        row.append(np.concatenate([eye.label(im, [(16, 12, q, 26, INK, "la")]),
                                   eye.label(df, [(16, 12, f"difference x 30, mean {e:.2f}% of white", 22, INK, "la")])], 0))
    eye.save(f"{OUT}/quality.png", np.concatenate(row, 1))


def clip(part=0, parts=1):
    """Frames of the flight. Split over `parts` processes."""
    os.makedirs(f"{OUT}/frames", exist_ok=True)
    n = 264
    key = np.array([13880, 9000, 5000, 3000, 1500, 700, 330, 150, 60, 10, -25, -55.0])
    s = np.interp(np.linspace(0, len(key) - 1, n), np.arange(len(key)), np.arcsinh(key / 60))
    s = np.convolve(np.pad(s, 12, mode="edge"), np.hanning(25) / np.hanning(25).sum(), "valid")
    ds = np.sinh(s) * 60
    # gains at a few distances, joined smoothly, so contrast never pumps
    p = sh.C("clip_gain.npz")
    if not os.path.exists(p):
        k = np.array([3200, 2400, 1500, 1000, 640, 400, 250, 150, 90, 50, 20, 0, -25, -55.0])
        np.savez(p, d=k, g=[shot(a, 96, 54, quality="default")[3] for a in k], h=home_view(480, 270)[2])
    q = np.load(p)
    gain = lambda d: np.exp(np.interp(np.arcsinh(d / 60), np.arcsinh(q["d"][::-1] / 60), np.log(q["g"][::-1])))
    for i in range(part, n, parts):
        d, f = ds[i], f"{OUT}/frames/{i:04d}.png"
        if os.path.exists(f):
            continue
        a = np.clip((np.log(d) - np.log(2300)) / np.log(3100 / 2300), 0, 1) if d > 2300 else 0.0
        a = a * a * (3 - 2 * a)
        g = gain(min(d, 3200))
        im = 0
        if a > 0:
            im = im + a * home_view(960, 540, min(d, 13879.0), gain=g * np.interp(d, [3000, 13880], [1, float(q["h"]) / g]))[0]
        if a < 1:
            im = im + (1 - a) * shot(d, 960, 540, gain=g, quality="reference" if d < 60 else "default")[0]
        eye.save(f, im, seed=i)


def still_life(w, h, spp=96):
    """Path traced balls on a white disc under equal light from all sides, light = 1. EXACT up to noise."""
    S = np.array([[-1.15, 0.8, 0.2, 0.8, 0.85], [0.55, 0.62, 0.75, 0.62, 0.35], [1.75, 0.5, -0.1, 0.5, 0.03],
                  [0.35, 0.28, 1.95, 0.28, 0.85]])              # x, y, z, radius, reflectance
    return _balls(S, w, h, spp)


@njit(parallel=True, fastmath=True)
def _balls(S, w, h, spp):
    out = np.zeros((h, w))
    for j in prange(h):
        np.random.seed(j * 7919 + 1)
        for i in range(w):
            t = 0.0
            for _ in range(spp):
                ox, oy, oz = 0.15, 2.1, 7.6
                dx = (i + np.random.random() - w / 2) / h * 0.62
                dy = -(j + np.random.random() - h / 2) / h * 0.62 - 0.20
                dz = -1.0
                f = 1.0
                for _ in range(12):
                    m = 1 / np.sqrt(dx * dx + dy * dy + dz * dz)
                    dx, dy, dz = dx * m, dy * m, dz * m
                    best, hit = 1e9, -1
                    for q in range(4):
                        cx, cy, cz = ox - S[q, 0], oy - S[q, 1], oz - S[q, 2]
                        b = cx * dx + cy * dy + cz * dz
                        e = b * b - (cx * cx + cy * cy + cz * cz) + S[q, 3] ** 2
                        if e > 0:
                            u = -b - np.sqrt(e)
                            if 1e-4 < u < best:
                                best, hit = u, q
                    if dy < -1e-6:
                        u = -oy / dy
                        if 1e-4 < u < best and (ox + dx * u) ** 2 + (oz + dz * u) ** 2 < 9.6:
                            best, hit = u, 4
                    if hit < 0:
                        break
                    ox, oy, oz = ox + dx * best, oy + dy * best, oz + dz * best
                    nx, ny, nz = 0.0, 1.0, 0.0
                    if hit == 4:
                        f *= 0.7
                    else:
                        r = S[hit, 3]
                        nx, ny, nz = (ox - S[hit, 0]) / r, (oy - S[hit, 1]) / r, (oz - S[hit, 2]) / r
                        f *= S[hit, 4]
                    z = 2 * np.random.random() - 1
                    a = 2 * np.pi * np.random.random()
                    r = np.sqrt(1 - z * z) * 0.9999
                    dx, dy, dz = nx + r * np.cos(a), ny + r * np.sin(a), nz + z * 0.9999
                    ox, oy, oz = ox + nx * 1e-4, oy + ny * 1e-4, oz + nz * 1e-4
                t += f
            out[j, i] = t / spp
    return out


def ages():
    """The whole sky by eye at nine ages, with white, grey and black balls in its light."""
    w, h = 800, 450
    q = still_life(w, h)[..., None]
    tiles = []
    for T in (8000, 5000, 3600, 2970, 2300, 1700, 1250, 900, 690):
        t = float(bg.age(T / bg.T0 - 1)) * 1000
        c, Y = eye.rgb(T)[0], float(eye.luminance(T)[0])
        # an eye adapts between about a hundredth and ten thousand cd/m^2; beyond, only part way
        ad = np.clip(Y, 0.004, None)
        ex = 0.42 / ad * max(1.0, Y / 3e7) ** 0.35
        im = eye.film(eye.glare(q * c, share=0.10), ex)
        name = f"{t * 1000:,.0f} thousand years" if t < 0.95 else f"{t:.1f} million years"
        word = f"{Y / 1.6e9:.2g} of the Sun's disc" if Y > 1e6 else ("a bright lamp" if Y > 1e4 else "a lit page" if Y > 50 else "twilight" if Y > 0.01 else "near the limit of sight")
        strip = np.broadcast_to(eye.film(c[None, None], 0.45 / 3e7), (40, w, 3))
        im = np.concatenate([im, strip, np.zeros((6, w, 3))])
        ink = (0.1, 0.09, 0.08) if im[:40].mean() > 0.6 else INK
        ink2 = (0.1, 0.09, 0.08) if im[h + 5:h + 30].mean() > 0.5 else DIM
        im = eye.label(im, [(16, 12, name, 28, ink, "la"), (16, 48, f"{T:,} K    {Y:.0e} cd/m2, {word}", 18, ink, "la"),
                            (16, h + 10, "one fixed exposure", 16, ink2, "la")])
        tiles.append(np.concatenate([im, np.zeros((im.shape[0], 6, 3))], 1))
    eye.save(f"{OUT}/ages.png", np.concatenate([np.concatenate(tiles[i:i + 3], 1) for i in (0, 3, 6)]))


def oval(img, w, back=(0.028, 0.03, 0.036)):
    D, m = sh.mollweide(w)
    return D, m[..., None], np.array(back)


def fullsky():
    m = sh.full_temperature()
    w = 2400
    D, a, bk = oval(None, w)
    t = sh.lookup(m, D)
    im = sh.scale(t, 330) * a + bk * (1 - a)
    pad = np.broadcast_to(bk, (90, w, 3))
    im = eye.label(np.concatenate([im, pad]), [(w // 2, w // 2 + 20, "seeded microwave sky, no galaxy in front.  False colour, -330 to +330 millionths of a degree", 30, INK, "ma")])
    eye.save(f"{OUT}/fullsky.png", im)


def galaxy_sky():
    m = sh.full_temperature()
    w = 2400
    D, a, bk = oval(None, w)
    t = sh.lookup(m, D)
    pad = np.broadcast_to(bk, (90, w, 3))
    c = sh.foreground_maps()
    import foreground as fg
    col = {k: sh.lookup(np.log(np.maximum(c[k], 1e-12)), D, 1) for k in ("tau", "ff", "sync")}
    col = {k: np.exp(v) for k, v in col.items()}
    em = fg.emission(col, 100.0)
    tot = t + sum(em.values()) * 1e6
    im = sh.wide_scale(tot) * a + bk * (1 - a)
    im = eye.label(np.concatenate([im, pad]), [(w // 2, w // 2 + 20, "the same sky from inside a disc galaxy, 100 GHz.  False colour, linear near zero, logarithmic above", 30, INK, "ma")])
    eye.save(f"{OUT}/fullsky-galaxy.png", im)


def bands():
    """Nine survey channels with beam and noise."""
    import foreground as fg
    m = sh.full_temperature()
    c = sh.foreground_maps()
    n = 768
    g = sp.Grid(n)
    G = g.directions()
    cmb = sh.lookup(m, G, 3)
    col = {k: np.exp(sh.lookup(np.log(np.maximum(c[k], 1e-12)), G, 1)) for k in ("tau", "ff", "sync")}
    w = 1000
    D, a, bk = oval(None, w)
    tiles = []
    rng = np.random.default_rng(4)
    for f, beam, noise in fg.CHANNELS:
        s = cmb + sum(fg.emission(col, f).values()) * 1e6
        if beam > 15:                     # narrower beams are lost in this map's 14 arcmin cells
            s = sh.smooth(s, beam, 767)
        # white noise of the survey on this pixel, deg^2 from the ring spacing
        px = np.degrees(np.pi / n) * np.degrees(2 * np.pi / g.nlon) * np.sqrt(1 - g.mu**2)[:, None]
        s = s + rng.normal(size=s.shape) * noise / np.sqrt(np.maximum(px, 1e-4))
        s = sh.lookup(s, D, 1)
        note = f"noise {noise:.2g} uK deg"
        if f > 400:                       # dust channels in intensity, as surveys give them
            k = {545: 58.04, 857: 2.27}[f]
            im = sh.wide_scale(s * k * 1e-6, lin=0.6, top=400.0)
            note = f"noise {noise * k * 1e-3:.2g} kJy/sr deg, scale 0 to 400 MJy/sr"
        else:
            im = sh.wide_scale(s)
        im = np.concatenate([im * a + bk * (1 - a), np.broadcast_to(bk, (56, w, 3))])
        tiles.append(eye.label(im, [(w // 2, w // 2 + 8, f"{f} GHz   beam {beam:.0f}'   {note}", 24, INK, "ma")]))
    eye.save(f"{OUT}/bands.png", np.concatenate([np.concatenate(tiles[i:i + 3], 1) for i in (0, 3, 6)]))


def patch_maps(w=1920, h=1080):
    """T, Q, U in uK on the deep patch, bent by the matter in front."""
    from scipy.ndimage import zoom, map_coordinates
    import patch as P
    t, e, l = (np.load(sh.C(f"patch_{k}.npy")) for k in "TEL")
    pix = np.radians(P.DEG) / P.W
    q, u = sh.polarise(e - e.mean(), pix)
    gy, gx = np.gradient(l, pix)                # rows run down
    m = 10                                      # cells trimmed from each side
    s = (P.W - 2 * m) / w
    j, i = np.mgrid[0:h, 0:w] * s
    j, i = j + (P.H - h * s) / 2, i + m
    at = lambda a: map_coordinates(a, [j, i], order=3, mode="nearest")
    dx, dy = at(gx) / pix, at(gy) / pix
    lens = lambda a: map_coordinates(a, [j + dy, i + dx], order=3, mode="nearest") * sh.UK
    return lens(t), lens(q), lens(u), at(l), P.DEG * s / P.W


def patch_sheet():
    t, q, u, l, px = patch_maps()
    h, w = t.shape
    im = sh.scale(t - t.mean(), 300)
    bar = int(1 / px)
    im[h - 50:h - 44, 40:40 + bar] = 0.05
    eye.save(f"{OUT}/patch.png", eye.label(im, [(40, h - 92, "1 degree", 26, INK, "la")]))
    # polarisation: texture along the polarised direction over temperature
    P = np.hypot(q, u)
    ang = 0.5 * np.arctan2(u, q)
    noise = np.random.default_rng(2).random((h, w))
    from scipy.ndimage import gaussian_filter
    noise = gaussian_filter(noise, 0.8)
    tx = sh.lic(noise, ang, 26)
    tx = (tx - tx.mean()) / tx.std()
    s = np.clip(P / 11.0, 0, 1)
    im = sh.scale(t - t.mean(), 300)
    im = np.clip(im * (1 + 0.16 * s * tx)[..., None] + 0.02 * (s * tx)[..., None], 0, 1)
    im[h - 50:h - 44, 40:40 + bar] = 0.05
    eye.save(f"{OUT}/patch-polarised.png", eye.label(im, [(40, h - 92, "1 degree", 26, INK, "la")]))
    print("rms T, P uK", t.std(), np.sqrt((P**2).mean()))


def clusters():
    """One merging cluster at five frequencies and in X-rays, with the real sky behind."""
    import cluster as cl
    import foreground as fg
    from scipy.ndimage import gaussian_filter, map_coordinates
    w, h, deg = 960, 540, 32 / 60
    a = np.radians((np.arange(w) - w / 2 + 0.5) / w * deg)
    X, Y = np.meshgrid(a, -a[(w - h) // 2:(w + h) // 2])
    p = sh.C("cluster.npy")
    if not os.path.exists(p):
        np.save(p, cl.merger(X[::1], Y[::1], n=110).astype(np.float32))
    m = np.load(p)
    t = np.load(sh.C("patch_T.npy")) * sh.UK
    s = deg / 16 * 960 / w
    j, i = np.mgrid[0:h, 0:w]
    back = map_coordinates(t, [270 + (j - h / 2) * s, 480 + (i - w / 2) * s], order=3)
    back = back - back.mean()
    rng = np.random.default_rng(8)
    pixmin = deg * 60 / w
    tiles = []
    for f in (30, 90, 150, 217, 280):
        d = (cl.sz_shape(f) * m[..., 0] - m[..., 1]) * sh.UK + back
        beam = {30: 1.6, 90: 2.0, 150: 1.4, 217: 1.0, 280: 0.8}[f] * 0.5
        d = gaussian_filter(d + rng.normal(size=d.shape) * 5.0 / pixmin * 0.6, beam / 2.355 / pixmin)
        tiles.append(eye.label(sh.scale(d, 420), [(16, 12, f"{f} GHz", 28, (1, 1, 1), "la")]))
    x = m[..., 2] / np.percentile(m[..., 2], 99.9)
    e = np.stack([x * 0.75, x * 0.52, x * 1.15], -1)
    rs = np.random.default_rng(1)
    st = np.zeros((h, w, 3))
    for _ in range(170):
        st[rs.integers(h), rs.integers(w)] += rs.pareto(1.3) * np.array([0.9, 0.8, 1.0]) * rs.uniform(0.6, 1.2, 3) * 1.6
    xr = eye.film(eye.glare(e * 2.2 + st + 0.012, share=0.16), 1.0)
    tiles.append(eye.label(xr, [(16, 12, "X-rays, same gas", 28, INK, "la")]))
    eye.save(f"{OUT}/cluster.png", np.concatenate([np.concatenate(tiles[:3], 1), np.concatenate(tiles[3:], 1)]))


NAMES = dict(approach=approach, heroes=heroes, truth=truth, clip=clip, quality=quality, ages=ages, fullsky=fullsky, galaxy=galaxy_sky, bands=bands,
             patch=patch_sheet, cluster=clusters)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    f = NAMES[sys.argv[1]]
    f(*map(int, sys.argv[3:]))
