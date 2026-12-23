"""The outward flight with the clock stopped: one unbroken line of sight from
here to the last scattering layer.

With the clock stopped, everything is seen on our past light cone: a place at
comoving distance X shows the age at which its light left. So the scene is
fixed, and flying outward is flying back in time. The path is cut in blocks;
each is drawn at its own redshift from the same seeded field as every other
picture. Speed varies: slow where there is something to see, fast in between,
with true motion blur.

usage: flight.py frames OUTDIR PART/PARTS [WIDTH HEIGHT]   then   flight.py opening OUTDIR   then   flight.py film OUTDIR FILE.mp4"""
from __future__ import annotations
import pathlib
import sys
import numpy as np
import cosmology as co
import film
import gas
import web_view as wv

FPS = 24
# (redshift, Mpc a frame while there, frames there); in between the speed rises and falls
STOPS = [(0.004, 0.55, 110), (0.5, 1.1, 80), (2.0, 1.1, 90), (4.0, 1.0, 70), (7.0, 0.8, 80), (11.0, 0.8, 70)]
CROSS = 46                              # frames between stops
AXIS = np.array([0.0, 34.0, 34.0])      # the line runs along +x, off the corner
TAN = np.tan(np.radians(34))
BLOCK = 64.0


def path():
    """Comoving distance of the camera at every frame, smooth in speed."""
    v = []
    for i, (z, s, n) in enumerate(STOPS):
        v += [s] * n
        if i + 1 < len(STOPS):
            here, there = co.comoving(z) + s * n, co.comoving(STOPS[i + 1][0])
            t = (np.arange(CROSS) + 0.5) / CROSS
            w = np.sin(np.pi * t) ** 2
            s2 = STOPS[i + 1][1]
            base = s * (1 - t) + s2 * t
            v += list(base + w * (there - here - base.sum()) / w.sum())
    x = co.comoving(STOPS[0][0]) + np.concatenate([[0], np.cumsum(v)])[:-1]
    x_end = x[-1]
    # the dark ages: even steps in log(1+z), then into the glow
    z0 = float(co.z_at_comoving(x_end + 60))
    lz = np.linspace(np.log(1 + z0), np.log(1 + 1150), 190)
    dark = co.comoving(np.expm1(lz))
    return np.concatenate([x, dark]), len(x)


_blocks = {}


def block(k, fast):
    """Matter and galaxies of one slab of the line, at its own redshift."""
    key = (k, fast)
    if key not in _blocks:
        while len(_blocks) > (9 if fast else 4):
            _blocks.pop(next(iter(_blocks)))
        side = 84.0 if not fast else 72.0
        lo = np.array([k * BLOCK - 3, AXIS[1] - side / 2, AXIS[2] - side * 0.31])
        z = float(co.z_at_comoving((k + 0.5) * BLOCK))
        D = float(co.growth(z))
        fine = 9 if not fast else 8
        hl = 9 if fast else (11 if z > 6 else 10)
        r = wv.Region(lo, np.array([BLOCK + 6 + 2 * fast, side, side * (0.62)]), fine, coarsest=6, halo_level=hl, refine=1 if fast else 2)
        m, rec = r.galaxies(z)
        _blocks[key] = (r, z, m, rec)
    return _blocks[key]


def veil_share(V, lead=14):
    """How far the gas has melted into its mean: complete before a fast stretch
    starts, so that the picture never jumps."""
    raw = np.clip((V - 1.5) / 4.0, 0, 1)
    out = raw.copy()
    for s in range(1, lead + 1):
        k = 1 - s / (lead + 1)
        k = k * k * (3 - 2 * k)
        out[:-s] = np.maximum(out[:-s], raw[s:] * k)
        out[s:] = np.maximum(out[s:], raw[:-s] * k)
    return out


def frame(x, v, W, H, w=0.0):
    """One picture from camera distance x, moving v Mpc in the frame time."""
    fast = v > 9
    far = 55.0
    eye0 = AXIS + np.array([x, 0, 0])
    # a slow roll and drift keep depth readable
    a = 0.10 * np.sin(x / 700)
    R = wv.look(eye0, eye0 + np.array([1, 0.06 * np.sin(x / 90), 0.05 * np.cos(x / 75)]), up=(0, np.sin(a), np.cos(a)))
    shut = 0.4 * v                                   # the shutter is open 40 % of a frame
    subs = 1 if v < 2 else int(np.clip(shut / 1.2, 3, 12))
    G = np.zeros((H, W, 3))
    C = np.zeros((H, W, 2))
    k0, k1 = int((x - 2) // BLOCK), int((x + far + shut) // BLOCK)
    n = 0
    z_here = float(co.z_at_comoving(x))
    for k in range(k0, k1 + 1):
        r, z, m, rec = block(k, fast)
        for s in range(subs if v < 9 else 0):
            eye = eye0 + np.array([shut * (s + 0.5) / subs if subs > 1 else 0.0, 0, 0])
            C += r.matter(z, eye, R, W, H, TAN, near=2.5, far=far, fade=34, sub=1, chunks=1, soft=1.0 if fast or z_here > 4 else 0.75, knots=v < 6) / subs
        unit = 1.0e-25 * (W / 1600) ** 2
        if v < 2:
            n += wv.draw_galaxies(G, m, rec, z, eye0, R, TAN, unit, near=1.2, far=far, fade=34, grow=6)
        else:
            wv.draw_streaks(G, m, rec, z, eye0, eye0 + np.array([shut, 0, 0]), R, TAN, unit * 4, far=far, fade=34)
    # at speed the gas of tens of Mpc blurs together: ease into its even mean,
    # which also keeps the picture from flashing
    veil = np.array([20.0, 20.0 * 0.03])
    C = C * (1 - w) + veil * w if v < 9 else np.broadcast_to(veil, C.shape).copy()
    return C, G, n, float(co.z_at_comoving(x))


def picture(C, G, z):
    col = C[..., 0] / 29
    heat = C[..., 1] / 29
    boost = np.interp(z, [0, 4, 7, 11, 14], [1, 1, 1.6, 2.6, 3.0])
    col = np.maximum(1 + (col - 1) * boost, 0.02)
    lift = 0.36 * np.log1p(0.9 * np.maximum(col - 0.45, 0)) ** 1.25 + 0.015 * col
    return wv.gas_colour(np.ones_like(col), heat / np.maximum(C[..., 0] / 29, 1e-9)) * lift[..., None] + G


def sky_glow(z):
    """The thermal sky as a local eye sees it, W-free relative units: colour
    and brightness of a black body at 2.7255 (1+z)."""
    T = 2.7255 * (1 + z)
    lam = np.linspace(0.36, 0.78, 200)
    x = np.minimum(14387.8 / (lam * T), 600)
    b = 1 / (lam**3 * np.expm1(x))                   # B_nu shape, common scale
    return film.to_rgb(lam, b)


_dark = None


def dark_frame(i, total, x, W, H):
    """Past the first stars: no light but the sky's own. Hydrogen is shown as
    a labelled 21 cm view that fades as the glow becomes visible."""
    global _dark
    z = float(co.z_at_comoving(x))
    if _dark is None:
        # small-scale matter near the line, slowly flowing past
        import web
        n = 160
        _dark = web.linear([4000, 0, 0], [420, n, n], 9, 1, False)[0]
    from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:H, 0:W]
    u, v = (2 * (xx + 0.5) / W - 1) * TAN, (1 - 2 * (yy + 0.5) / H) * TAN * H / W
    acc = np.zeros((H, W))
    ns = 26
    s0 = 230 * i / total
    for s in range(ns):
        d = 6 + 74 * ((s + 1 - (s0 / 6) % 1) / ns) ** 1.3
        q = [np.clip(np.full_like(u, s0 + d + 40), 0, 419), 80 + u * d, 80 + v * d]
        w = np.exp(-((d / 60) ** 2)) * min(1, (d - 6) / 6)
        acc += w * map_coordinates(_dark, q, order=1, mode="wrap")
    acc /= np.std(acc) + 1e-9
    t21 = float(gas.brightness21(min(z, 290.0)))
    strength = np.clip(abs(t21) / 42, 0, 1) ** 0.6
    base = np.exp(0.55 * acc) * 0.16 * strength
    fog = np.stack([0.16 * base, 0.55 * base, 0.85 * base], -1)
    glow = sky_glow(z)
    y = glow @ np.array([0.21, 0.72, 0.07])
    ref = sky_glow(1089) @ np.array([0.21, 0.72, 0.07])
    # camera: opens up in the dark, stops down as the sky turns bright
    seen = y / ref
    expo = 1 / (seen + 2e-9) ** 0.86
    g = glow / ref * expo * 0.9
    dim = np.clip(1 - (z - 250) / 250, 0, 1)
    ripple = 1 + 0.03 * acc * np.clip((z - 500) / 500, 0, 1)
    return fog * dim + g[None, None] * ripple[..., None] * np.clip((z - 60) / 200, 0, 1) ** 2, z, t21


def words(z, v, n, dark=None):
    t = float(co.age(z))
    age = f"{t:.1f} billion years" if t >= 1 else (f"{t * 1e3:.0f} million years" if t > 0.0015 else f"{t * 1e6:,.0f} years")
    a = [f"{age} after the start    z = {z:.2f}" if z < 20 else f"{age} after the start    z = {z:.0f}"]
    if dark is None and v > 6:
        a.append("at speed: galaxies as streaks, gas blurred to its mean")
    elif dark is None:
        a.append("gas: labelled view    galaxies: their own light, sizes enlarged" + ("    gas contrast raised" if z > 5 else ""))
    elif z < 250:
        a.append(f"dark ages: an eye sees nothing. Blue-green: hydrogen at 21 cm, {dark:.0f} mK (labelled view)")
    elif z < 1000:
        a.append(f"the sky itself begins to glow: {2.7255 * (1 + z):.0f} K. Camera stopped down to follow")
    else:
        a.append(f"last scattering: {2.7255 * (1 + z):.0f} K, fog closes in. Beyond here, light cannot travel")
    return a


def frames(out, part, parts, W, H):
    X, nlit = path()
    V = np.gradient(X)
    melt = veil_share(V[:nlit])
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    N = len(X)
    # whole runs of frames per worker, so that blocks are reused
    for i in range(N * part // parts, N * (part + 1) // parts):
        f = pathlib.Path(out) / f"f{i:05d}.png"
        if f.exists():
            continue
        if i < nlit:
            C, G, n, z = frame(X[i], V[i], W, H, melt[i])
            img = picture(C, G, z)
            # cross into the dark over the last second
            w = np.clip((nlit - i) / 30, 0, 1)
            if w < 1:
                d, _, _ = dark_frame(0, N - nlit, X[nlit], W, H)
                img = img * w + d * (1 - w)
            u, _ = film.develop(img, exposure=1.35 * np.interp(z, [0, 1.5], [2.0, 1.0]), share=0.035, sat=1.2)
            u = film.label(u, words(z, V[i], n), size=max(14, W // 70), at=(W // 55, H // 36))
        else:
            img, z, t21 = dark_frame(i - nlit, N - nlit, X[i], W, H)
            u, _ = film.develop(img, exposure=1.0, share=0.02, sat=1.1)
            u = film.label(u, words(z, 0, 0, t21), size=max(14, W // 70), at=(W // 55, H // 36))
        film.save(f, u)


def opening(out, W, H, n=84):
    """Leaving home: pull back from a spiral of our own galaxy's mass until it is
    a dot. One march, then scaled: perspective inside the galaxy is frozen.
    Ends in a slow dissolve to the outward view (the camera turns round)."""
    import galaxies as ga
    import galaxy_view as gv
    import scenes
    from PIL import Image
    from scipy import sparse
    H_, ks = scenes.life()
    z, r = scenes.life_records(H_, ks[0])[-1]
    g = gv.pick(r, 0)
    w0 = 100.0
    img, tr, _ = gv.render(g, 2 * W, 2 * H, incl=52, az=30, ss=1, steps=150, width_kpc=w0)
    # fade the frame of the still to nothing, so that no edge shows as it shrinks
    ey, ex_ = np.linspace(-1, 1, 2 * H)[:, None], np.linspace(-1, 1, 2 * W)[None, :]
    img = img * (np.clip((1 - abs(ey)) / 0.25, 0, 1) * np.clip((1 - abs(ex_)) / 0.25, 0, 1))[..., None]
    _, ex = film.develop(img, key=0.9, pct=99.4)
    img = img * ex / 1.35
    np.save(pathlib.Path(out) / "home.npy", img.astype(np.float32))
    rng = np.random.default_rng(8)
    first = np.asarray(Image.open(pathlib.Path(out) / "f00000.png")).astype(float)
    # neighbours: far enough to stay put while home shrinks
    m = 260
    M = 10 ** rng.uniform(10.6, 12.6, m)
    q = ga.record(rng.integers(1, 2**62, m).astype(np.uint64), M, ga.mean_growth(M, 0.0), 0.0)
    c = wv.galaxy_rgb(q, 0.0)
    pos = rng.random((m, 2))
    dist = 8 + 60 * rng.random(m) ** (1 / 3)
    for i in range(n):
        s = 0.55 * np.exp(np.log(110.0) * (i / (n - 1)) ** 1.5)            # field of view in units of w0
        fr = np.zeros((H, W, 3), np.float32)
        # sample the still at the pixel centres of this frame, area-averaged
        k = max(int(np.ceil(2 * s)), 1)
        t = (np.arange(k) + 0.5) / k - 0.5
        px = W + 2 * s * ((np.arange(W)[:, None] + 0.5 + t) - W / 2).ravel()
        py = H + 2 * s * ((np.arange(H)[:, None] + 0.5 + t) - H / 2).ravel()
        ok_x, ok_y = (px >= 0) & (px < 2 * W - 1), (py >= 0) & (py < 2 * H - 1)
        fx = sparse.csr_matrix((np.full(ok_x.sum(), 1 / k), (np.repeat(np.arange(W), k)[ok_x], px[ok_x].astype(int))), shape=(W, 2 * W))
        fy = sparse.csr_matrix((np.full(ok_y.sum(), 1 / k), (np.repeat(np.arange(H), k)[ok_y], py[ok_y].astype(int))), shape=(H, 2 * H))
        fr = np.stack([(fx @ (fy @ img[..., c_]).T).T for c_ in range(3)], -1)
        b = np.zeros((H, W, 3))
        wv._stamps(b, pos[:, 0] * W, pos[:, 1] * H, c / c.mean() / (dist / 40)[:, None] ** 2 * 0.8,
                   np.clip(9 * q["re"] / dist * 0.12, 0.55, 5), np.maximum(abs(q["face"]), 0.25), q["roll"])
        u, _ = film.develop(fr + b * (0.25 + 0.75 * i / n), exposure=1.35, share=0.03)
        u = film.label(u, ["today: a spiral of the Milky Way's mass, in our made universe", f"view {w0 * s:,.0f} kpc wide"], size=max(14, W // 70), at=(W // 55, H // 36))
        k = np.clip((i - n + 20) / 20, 0, 1)
        u = (u * (1 - k) + first * k).astype(np.uint8)
        film.save(pathlib.Path(out) / f"a{i:05d}.png", u)


if __name__ == "__main__":
    if sys.argv[1] == "frames":
        p, n = map(int, sys.argv[3].split("/"))
        W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1280, 720)
        frames(sys.argv[2], p, n, W, H)
    elif sys.argv[1] == "opening":
        opening(sys.argv[2], 1280, 720)
    elif sys.argv[1] == "one":
        W, H = 1280, 720
        X, nlit = path()
        V = np.gradient(X)
        print(len(X), "frames,", nlit, "lit; top speed", V.max())
    else:
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-pattern_type", "glob", "-i", f"{sys.argv[2]}/[af]*.png", "-c:v", "libx264", "-crf", "20",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[3]], check=True)
