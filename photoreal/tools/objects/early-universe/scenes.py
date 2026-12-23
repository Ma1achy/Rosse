"""All still pictures. usage: scenes.py OUTDIR NAME [NAME...]   (names below)"""
import sys
import time
import numpy as np
import cosmology as co
import film
import galaxies as ga
import light
import web
import web_view as wv

OUT = "out"
W, H = 1600, 900
STEP = 1.0                         # step count factor, lowered by quick.py


def steps(n):
    return int(n * STEP)


def age_text(z):
    t = float(co.age(z))
    return f"{t:.1f} billion years" if t >= 1 else f"{t * 1000:.0f} million years"


# --- the web at five ages: one place, one camera --------------------------------
WEB_BOX = ([-4, 0, 0], [118.0, 104, 66])
WEB_EYE, WEB_AT = np.array([8.0, 52, 33]), [60, 52, 31]


def _web(z, level, boost=1.0):
    reg = wv.Region(*WEB_BOX, level, coarsest=6)
    R = wv.look(WEB_EYE, WEB_AT)
    tanx = np.tan(np.radians(33))
    c = reg.matter(z, WEB_EYE, R, W, H, tanx, near=5, far=105, fade=70, sub=2)
    m, r = reg.galaxies(z)
    g = np.zeros((H, W, 3))
    n = wv.draw_galaxies(g, m, r, z, WEB_EYE, R, tanx, 1.6e-25, near=5, far=105, fade=70, grow=6)
    col = c[..., 0] / 55                              # mean column over the depth of view
    heat = c[..., 1] / 55
    # the smooth part is a veil: show what rises above it, more gently later on
    if boost > 1:                                    # early: raise the contrast, and say so
        col = np.maximum(1 + (col - 1) * boost, 0.02)
    x = np.maximum(col - 0.45, 0)
    lift = 0.42 * np.log1p(0.9 * x) ** 1.25 + 0.02 * col
    img = wv.gas_colour(np.ones_like(col), heat / np.maximum(col, 1e-9)) * lift[..., None] + g
    u, _ = film.develop(img, exposure=1.35, share=0.035, sat=1.2)
    what = f"{n} galaxies in view" if n else "no halo yet above 10^11 Msun"
    u = film.label(u, [f"{age_text(z)} after the start   (z = {z:g})", "gas: labelled view, violet cool, amber hot; galaxies: their own light, drawn 6 times too large", what + (f"; gas contrast raised {boost:g} times" if boost > 1 else "")],
                   bar=(int(W / 2 / tanx * 10 / 52), "10 comoving Mpc at mid depth"))
    film.save(f"{OUT}/web_z{z:g}.png", u, img)


# --- one galaxy close up ----------------------------------------------------------
def background(img, tr, seed, z, amount=1.0):
    """Real galaxies of the same record behind and around, as distant points."""
    rng = np.random.default_rng(seed)
    n = 420
    lm = 8.2 + rng.exponential(0.45, n)
    M = 10 ** np.clip(11.2 + (lm - 9.5) * 0.8, 10, 13)
    r = ga.record(rng.integers(1, 2**62, n).astype(np.uint64), M, ga.mean_growth(M, z), z)
    c = wv.galaxy_rgb(r, z, shift=0.0)
    b = np.zeros_like(img)
    d = 60 * rng.random(n) ** (1 / 3) + 3
    f = c / c.mean() / (d / 30)[:, None] ** 2 * amount * np.percentile(img.mean(-1), 97) * 5
    s = np.clip(5.0 * r["re"] / d * 1.2, 0.55, 14)
    wv._stamps(b, rng.random(n) * img.shape[1], rng.random(n) * img.shape[0], f, s, np.maximum(abs(r["face"]), 0.25), r["roll"])
    return img + b * tr


def find(z, Mh, want, tries=4000, seed=5):
    """First seeded galaxy of this halo mass and age that is of the kind asked."""
    ids = (np.arange(tries, dtype=np.uint64) + np.uint64(seed * 100003)) * np.uint64(2654435761)
    M = np.full(tries, float(Mh))
    r = ga.record(ids, M, ga.mean_growth(M, z), z)
    s = want(r)
    return int(np.argmax(np.where(np.isfinite(s), s, -np.inf))), r


def _close(name, z, Mh, want, title, incl=50, az=20, key=0.75, pct=99.2, ss=2, steps_=110, width=None, change=None, wide=None):
    import galaxy_view as gv
    i, r = find(z, Mh, want)
    g = gv.pick(r, i)
    if change:
        g.update(change(g))
    width = wide * g["re"] / 1.68 if wide else width
    img, tr, s = gv.render(g, W, H, incl=incl, az=az, ss=ss, steps=steps_, width_kpc=width)
    img = background(img, tr, i, z)
    u, _ = film.develop(img, key=key, pct=pct)
    kpc = 10 ** np.floor(np.log10(s["width"] / 4))
    kpc *= 5 if s["width"] / kpc > 30 else (2 if s["width"] / kpc > 12 else 1)
    u = film.label(u, [title, f"z = {z:g}, {age_text(z)} after the start, in its own visible light",
                       f"stars {g['Ms']:.1e} Msun, making {g['sfr']:.3g} Msun a year, gas/stars {g['mu']:.2g}"],
                   bar=(int(W * kpc / s["width"]), f"{kpc:g} kpc"))
    film.save(f"{OUT}/{name}.png", u, img)
    print(name, {k: (float(np.round(g[k], 3))) for k in ("Ms", "sfr", "re", "mu", "settled", "clumpy", "auv", "quiet", "lagn")}, "nucleus tau", s["tau_nuc"], flush=True)


# --- lit gas ------------------------------------------------------------------------
HB = 1.24e-25                     # erg cm^3/s, H-beta at 10^4 K


def biggest(lo, size, level, z, coarsest, target=None):
    H_ = web.halos(lo, size, level, 1, coarsest=coarsest)
    i = web.alive(H_, z)
    M = web.mass_now(H_, i, z)
    j = np.argmax(M) if target is None else np.argmin(abs(np.log(M / target)))
    k = i[j]
    return H_, k, H_.position(np.array([k]), z)[0], M[j]


def _put_star(img, eye, R, tanx, at, L_lam_rgb, n0, box_cm, eps):
    """A point of known luminosity (erg/s/micron) on a marched picture whose
    unit is eps * n0^2 * box length."""
    import galaxy_view as gv
    d = (np.atleast_2d(at) - eye) @ R.T
    px, py = (d[:, 0] / d[:, 2] / tanx + 1) * W / 2 - 0.5, (1 - d[:, 1] / d[:, 2] / tanx * W / H) * H / 2 - 0.5
    area = (2 * d[:, 2] * tanx / W * box_cm) ** 2
    gv.add_points(img, px, py, np.atleast_2d(L_lam_rgb) / (eps * n0**2 * box_cm) / area[:, None])


def hot_star(T, Lbol):
    lam = light.WAVE
    x = 14387.8 / (lam * T)
    lamL = Lbol * 15 / np.pi**4 * x**4 / np.expm1(np.minimum(x, 500))
    return film.to_rgb(lam, lamL / lam * lam**2 / 0.55**2)


def _first_wide():
    import glow_view as gl
    z, L = 22.0, 0.56
    c = np.array([30.49472946, 30.59747267, 31.21299271])       # found by `biggest`, level 16
    b = gl.block(c, L, 16, z, N=192)
    Lp = L / (1 + z) * 1e3
    n0 = co.NH0 * (1 + z) ** 3
    src = np.array([0.5, 0.5, 0.5])
    core, det = np.zeros(5), np.array([0.32, 22.0])
    fr = gl._fronts(b, src, core, det, 7, n0, Lp * gl.KPC, 1.4e50, 2.5e6 * 3.156e7, 1.0, 128, 256, np.array([0, 0, 1.0]), 1.0)
    eye = np.array([0.50, 0.03, 0.60])
    R, tanx = wv.look(eye, [0.5, 0.5, 0.49]), 0.72
    e = gl.nebula_rgb(2e4, 0, 0.35)
    neu = np.array([0.05, 0.10, 0.30]) * e.max() * 0.10
    img, tr = gl._march(b, W, H, eye, R, tanx, src, core, det, 7, fr, e, neu, e * 0.25, np.array([1.0, 0.8, 0.6]) * 0.05, steps(240), 1.5,
                        np.array([0, 0, 1.0]), 1.0, 0.035, 0.0)
    _put_star(img, eye, R, tanx, src, hot_star(1.0e5, 1.7e6 * 3.83e33), n0, Lp * gl.KPC, HB * 0.55)
    u, _ = film.develop(img, key=0.55, pct=99, share=0.05, sat=1.0)
    u = film.label(u, ["A first star clears its surroundings", f"z = 22, {age_text(22)} after the start. One star of 120 Msun at the end of its 2.5 million years",
                       f"glowing gas reaches {np.median(fr) * Lp:.1f} kpc; the dim blue outside is unlit gas (labelled view, it does not shine)"],
                   bar=(int(W / 2 / tanx / 0.5 / Lp * 2), "2 kpc"))
    film.save(f"{OUT}/first_star_wide.png", u, img)
    print("front kpc", np.percentile(fr, [5, 50, 95]) * Lp)


def _first_near(dead=False):
    import glow_view as gl
    Lp = 0.52                                                    # kpc across
    n0 = 0.35
    g = np.full((8, 8, 8), 0.12, np.float32)
    src = np.array([0.5, 0.5, 0.5])
    # the core has been blown out: thin inside, a swept shell at 30 km/s x 2.5 Myr
    core = np.array([3.0, 0.16, 1.1, 0.17, 5.0])
    det = np.array([1.05, 5.0])
    fr = gl._fronts(g, src, core, det, 11, n0, Lp * gl.KPC, 1.4e50, 2.5e6 * 3.156e7, 1.0, 128, 256, np.array([0, 0, 1.0]), 1.0)
    fr = np.maximum(fr, 0.33)
    eye = np.array([0.42, 0.02, 0.58])
    R, tanx = wv.look(eye, [0.5, 0.5, 0.5]), 0.70
    e = gl.nebula_rgb(2.2e4, 0, 0.45)
    zero = np.zeros(3)
    img, tr = gl._march(g, W, H, eye, R, tanx, src, core, det, 11, fr, e, zero, e * 0.2, zero, steps(260), 1.4, np.array([0, 0, 1.0]), 1.0, 0.08, 0.0)
    title = ["Inside the nebula of the first stars", "hydrogen and helium only, at 22,000 K: no dust, no metals. A small cluster, the largest star 120 Msun"]
    if dead:
        # 25,000 years after a pair-instability explosion: ejecta in free flight
        # plow into the thin gas; the first oxygen glows green, hydrogen red
        d2 = np.array([1.5, 16.0])
        one = np.full((128, 256), 0.9)
        thin = np.zeros((8, 8, 8), np.float32)
        a = 0.0
        # heavy elements inside, hydrogen swept up outside: two torn shells
        for rs, seed, col in ((0.088, 23, gl.nebula_rgb(1.5e4, 28.0, 0.0, metals=4.0) / 28 * 0.42), (0.112, 41, gl.nebula_rgb(0.8e4) * 0.30)):
            shell = np.array([1e-6, 1.0, 1.0, rs, 9.0])
            q, _ = gl._march(thin, W, H, eye, R, tanx, src, shell, d2, seed, one, col, zero, zero, zero, steps(300), 1.4, np.array([0, 0, 1.0]), 1.0, 0.02, 0.0)
            a = a + q
        img = img * 0.22 + a
        title = ["The first explosion", "25,000 years after a star of 200 Msun tore itself apart: oxygen inside (blue-green), swept-up hydrogen outside (red); the old nebula fades behind"]
    else:
        rng = np.random.default_rng(3)
        n = 14
        at = np.vstack([src, src + rng.normal(0, 0.012, (n, 3))])
        m = np.concatenate([[120], 10 ** rng.uniform(0.7, 1.9, n)])
        Lb = 1.7e6 * (m / 120) ** 1.5 * 3.83e33
        T = 1e5 * np.minimum((m / 120) ** 0.15, 1)
        _put_star(img, eye, R, tanx, at, np.stack([hot_star(t, l) for t, l in zip(T, Lb)]), n0, Lp * gl.KPC, HB * 0.55)
    img = background(img, np.ones_like(img), 9, 22.0, 0.25)
    u, _ = film.develop(img, key=0.62, pct=98.5, share=0.05, sat=1.0)
    u = film.label(u, title, bar=(int(W / 2 / tanx / 0.48 / Lp * 0.1), "100 pc"))
    film.save(f"{OUT}/{'first_explosion' if dead else 'first_stars_near'}.png", u, img)


def _bubble():
    import gas
    import glow_view as gl
    z = 11.0
    H_, k, c, M = biggest([200, 0, 0], 34.0, 12, z, 8)
    L = 10.0
    b = gl.block(c, L, 12, z, N=200, sub=2)
    Lp = L / (1 + z) * 1e3
    n0 = co.NH0 * (1 + z) ** 3
    H_ = web.halos((c - 6.5).tolist(), 13.0, 13, 1, coarsest=8)         # fainter ones, same universe
    m = web.members(H_, z)
    r = ga.record(web.names(H_, m.i), m.M, m.growth, z, m.infall)
    x = (m.x - c) / L + 0.5
    near = np.linalg.norm(x - 0.5, axis=1) < 0.12
    Q = r["sfr"][near].sum() * gas.XI * gas.F_ESC
    src = np.array([0.5, 0.5, 0.5])
    core, det = np.zeros(5), np.array([0.25, 16.0])
    fr = gl._fronts(b, src, core, det, 5, n0, Lp * gl.KPC, Q, 1.2e8 * 3.156e7, 3.0, 128, 256, np.array([0, 0, 1.0]), 1.0)
    eye = np.array([0.455, 0.385, 0.535])
    R, tanx = wv.look(eye, [0.5, 0.5, 0.495]), 0.95
    neu = np.array([0.08, 0.20, 0.52])
    rim = np.array([1.0, 0.42, 0.62]) * 0.75
    img, tr = gl._march(b, W, H, eye, R, tanx, src, core, det, 5, fr, np.array([0.02, 0.02, 0.03]) * 0.4, neu, rim, np.array([1.6, 1.3, 1.0]) * 1.5, steps(220), 1.2,
                        np.array([0, 0, 1.0]), 1.0, 0.022, 0.0)
    g = np.zeros_like(img)
    ok = np.all((x > 0.02) & (x < 0.98), 1)
    d = (x[ok] - eye) @ R.T
    ok2 = d[:, 2] > 0.02
    col = wv.galaxy_rgb({q: (v[ok][ok2] if isinstance(v, np.ndarray) else v) for q, v in r.items()}, z)
    d = d[ok2]
    px, py = (d[:, 0] / d[:, 2] / tanx + 1) * W / 2, (1 - d[:, 1] / d[:, 2] / tanx * W / H) * H / 2
    f = col / col.max() / (d[:, 2] / 0.13)[:, None] ** 2 * 900
    wv._stamps(g, px, py, f, np.full(len(px), 0.9), np.ones(len(px)), np.zeros(len(px)))
    img = img + g * np.sqrt(tr)
    u, _ = film.develop(img, key=0.5, pct=97, share=0.06)
    u = film.label(u, ["A first galaxy in the bubble it has cleared", f"z = {z:g}, {age_text(z)} after the start. {int(near.sum())} galaxies made it; radius {np.median(fr) * Lp:.0f} kpc",
                       "blue fog: neutral hydrogen, pink skin: gas being ionised now (labelled view). Galaxies: their own light"],
                   bar=(int(W / 2 / tanx / 0.128 / Lp * 50), "50 kpc at the galaxy"))
    film.save(f"{OUT}/first_galaxy_bubble.png", u, img)
    print("halo", f"{M:.2e}", "sfr", r["sfr"][near].sum(), "front kpc", np.percentile(fr, [5, 50, 95]) * Lp, "galaxies", len(px), flush=True)


def _quasar():
    import glow_view as gl
    z = 3.1
    H_, k, c, M = biggest([300, 0, 0], 72.0, 9, z, 6, 4e12)
    L = 1.5                                                    # cMpc: 366 kpc
    b = gl.block(c, L, 14, z, N=200, sub=2)
    Lp = L / (1 + z) * 1e3
    rv = co.r200(M, z) * 1e3
    src = np.array([0.5, 0.5, 0.5])
    # cold gas in the halo: r^-2 clumps and streams, two cones lit
    core = np.array([900.0, 0.014, 0.98, 0.0, 0.0])
    det = np.array([1.05, 8.0])
    axis = np.array([0.55, -0.35, 0.76])
    axis /= np.linalg.norm(axis)
    fr = gl._fronts(b, src, core, det, 31, 1e-5, Lp * gl.KPC, 1e57, 1e6 * 3.156e7, 0.0, 128, 256, axis, 0.45)
    eye = np.array([0.42, 0.03, 0.60])
    R, tanx = wv.look(eye, [0.5, 0.5, 0.5]), 0.66
    e = gl.nebula_rgb(1.5e4, 0.0, 0.0, shift=z, lya=23.0) * 0.02
    from scipy.ndimage import gaussian_filter
    fr = gaussian_filter(fr, (3, 4), mode=("nearest", "wrap"))
    img, tr = gl._march(0.12 * np.minimum(b, 25), W, H, eye, R, tanx, src, core, det, 31, fr, e, e * 0.0, e * 0.0, np.zeros(3), steps(260), 1.4, axis, 0.45, 0.12, 0.22)
    img = img / np.percentile(img.max(-1), 99) * 1.0
    import galaxy_view as gv
    q = film.to_rgb(light.WAVE, light.quasar(), z)
    d = (src - eye) @ R.T
    gv.add_points(img, np.array([(d[0] / d[2] / tanx + 1) * W / 2]), np.array([(1 - d[1] / d[2] / tanx * W / H) * H / 2]), (q / q.max() * 60000)[None])
    # companions around it
    m = web.members(H_, z)
    x = (m.x - c) / L + 0.5
    ok = np.all((x > -3) & (x < 4), 1)
    r = ga.record(web.names(H_, m.i), m.M, m.growth, z, m.infall)
    d = (x[ok] - eye) @ R.T
    s = d[:, 2] > 0.05
    col = wv.galaxy_rgb({a: (v[ok][s] if isinstance(v, np.ndarray) else v) for a, v in r.items()}, z, shift=z)
    d = d[s]
    wv._stamps(img, (d[:, 0] / d[:, 2] / tanx + 1) * W / 2, (1 - d[:, 1] / d[:, 2] / tanx * W / H) * H / 2,
               col / col.max() / (d[:, 2] / 0.5)[:, None] ** 2 * 300, np.maximum(r["re"][ok][s] / Lp / d[:, 2] / tanx * W / 2, 0.7), np.full(len(d), 0.7), r["roll"][ok][s])
    img = background(img, np.ones_like(img), 4, 3.1, 0.12)
    u, _ = film.develop(img, exposure=1.1, share=0.03, sat=0.9)
    u = film.label(u, ["A quasar lights its halo", f"z = 3.1, {age_text(3.1)} after the start, colours as they reach us: Lyman-alpha arrives as blue-green light",
                       f"halo of {M:.1e} Msun, radius {rv:.0f} kpc; two cones are lit, the rest lies in the shadow of the torus"],
                   bar=(int(W / 2 / tanx / 0.5 / Lp * 50), "50 kpc"))
    film.save(f"{OUT}/quasar_halo.png", u, img)
    print("halo", f"{M:.2e}", flush=True)


# --- one galaxy at ten ages ------------------------------------------------------------
def line_of(H_, k, z):
    """The rung of galaxy `k` (a last patch) that is alive at z, or -1."""
    D = float(co.growth(z))
    while k >= 0 and H_.D[k] > D:
        k = H_.main[k]
    return k


def life(target=1.5e12, box=64.0, lo=(400, 0, 0)):
    """Present-day galaxies near this halo mass, each followed on a finer
    ladder. The coarse and fine lists share their addresses: same galaxy."""
    H_ = web.halos(list(lo), box, 10, 1, coarsest=6)
    a = web.alive(H_, 0.0)
    a = a[np.all((H_.q[a] > np.array(lo) + 6) & (H_.q[a] < np.array(lo) + box - 6), 1)]
    M = web.mass_now(H_, a, 0.0)
    early = np.array([(line_of(H_, k, 2.2) >= 0) for k in a])
    pick_ = a[np.argsort(abs(np.log(M / target)) + 3.0 * ~early)[:14]]
    ids = web.names(H_, pick_)
    r = ga.record(ids, web.mass_now(H_, pick_, 0.0), np.full(len(ids), 60.0), 0.0)
    s = r["quiet"] * 4 - 1.0 * r["arms"] + abs(np.log10(r["Ms"]) - 10.6) + 0.5 * r["bar"]
    best = None
    for k in pick_[np.argsort(s)[:4]]:
        q = H_.q[k]
        F = web.halos((q - 2.4).tolist(), 4.8, 12, 1, coarsest=6)
        same = np.flatnonzero((F.level == H_.level[k]) & np.all(F.cell == H_.cell[k], 1) & (abs(F.R - H_.R[k]) < 1e-6))
        if not len(same):
            continue
        M_ = [web.mass_now(F, np.array([j]), z)[0] if (j := line_of(F, same[0], z)) >= 0 else 0 for z in co.z_at_age(np.array(AGES))]
        M_ = np.array([m for m in M_ if m > 0])
        jump = np.log(M_[1:] / M_[:-1]).max() + 0.8 * (len(AGES) - len(M_))
        print("candidate", k, len(M_), round(float(jump), 2), flush=True)
        if best is None or jump < best[0]:
            best = (jump, F, same)
    return best[1], best[2]


AGES = (0.45, 0.75, 1.2, 1.8, 2.6, 3.8, 5.5, 8.0, 10.8, 13.7)


def life_records(H_, k):
    out = []
    for t in AGES:
        z = float(co.z_at_age(t))
        j = line_of(H_, k, z)
        if j < 0:
            out.append(None)
            continue
        i = np.array([j])
        M = web.mass_now(H_, i, z)
        r = ga.record(web.names(H_, np.array([k])), M, web.growth_rate_of(H_, i, z), z)
        out.append((z, r))
    return out


def _ages():
    import galaxy_view as gv
    from PIL import Image
    H_, ks = life()
    best, rec = None, None
    for k in ks:                                   # a galaxy like ours: still forming stars, long traced
        q = life_records(H_, k)
        s = sum(v is not None for v in q)
        if best is None or s > best:
            best, rec = s, q
    w, h = W * 2 // 5, int(W * 2 // 5 * 0.8)
    tiles = []
    width = 44.0
    for t, q in zip(AGES, rec):
        if q is None:
            tiles.append(film.label(np.zeros((h, w, 3), np.uint8), [f"{t:g} billion years", "still below our mass limit"], size=20))
            continue
        z, r = q
        g = gv.pick(r, 0)
        # one true scale for all; the march is confined to the galaxy itself
        img, tr, s = gv.render(g, w, h, incl=42, az=30, ss=1 if STEP < 1 else 2, steps=int(120 * STEP), width_kpc=width)
        img = background(img, tr, 5, z, 0.3)
        u, _ = film.develop(img, key=0.9, pct=99.6 if g["re"] > 2 else 99.9)
        tiles.append(film.label(u, [f"{t:g} billion years   z = {z:.1f}", f"halo {g['Mh']:.1e}  stars {g['Ms']:.1e} Msun", f"{g['sfr']:.2g} Msun a year, {'settled disc' if g['settled'] > .7 else 'unsettled'}"],
                                bar=(int(w * 10 / width), "10 kpc"), size=20, at=(18, 14)))
        print(t, round(z, 2), {a: float(np.round(g[a], 3)) for a in ("Mh", "Ms", "sfr", "re", "mu", "settled", "quiet")}, flush=True)
    film.save(f"{OUT}/one_galaxy_ten_ages.png", np.vstack([np.hstack(tiles[:5]), np.hstack(tiles[5:])]))


# --- the same sky as an infrared deep field ---------------------------------------------
def cone(pattern="out/cone_[0-9].npz"):
    import glob
    f = [np.load(p) for p in sorted(glob.glob(pattern))]
    return {k: np.concatenate([q[k] for q in f]) for k in f[0].files}


def cone_records(c):
    """Records and band fluxes (nJy) of every galaxy on the light cone."""
    order = np.argsort(c["z"])
    c = {k: v[order] for k, v in c.items()}
    parts, flux = [], []
    bands = ("f090w", "f115w", "f200w", "f444w", "f606w")
    edges = np.unique(np.searchsorted(c["z"], np.expm1(np.arange(0.0, 2.8, 0.02))))
    edges = np.append(edges, len(c["z"]))
    for a, b in zip(edges[:-1], edges[1:]):
        if a == b:
            continue
        s = slice(a, b)
        z = float(c["z"][s].mean())
        r = ga.record(c["id"][s], c["M"][s], c["growth"][s], z, c["infall"][s])
        f = np.empty((b - a, len(bands)))
        for i in range(b - a):
            o, y, n = light.spectrum(r["Ms"][i], r["sfr"][i], z, r["auv"][i], r["quiet"][i], r["lagn"][i], bool(r["red"][i]))
            f[i] = [light.flux_njy(light.band_mean(o + y + n, z, light.BANDS[q]), z) for q in bands]
        flux.append(f * c["fade"][s][:, None])
        parts.append(r)
    rec = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if isinstance(parts[0][k], np.ndarray)}
    return c, rec, np.concatenate(flux), bands


def _deep():
    import galaxy_view as gv
    c, r, f, bands = cone_records(cone())
    np.savez("out/cone_flux.npz", f=f, z=c["z"], Ms=r["Ms"], muv=r["muv_seen"], re=r["re"], red=r["red"], lagn=r["lagn"], ty=c["x"][:, 1] / c["x"][:, 0], tz=c["x"][:, 2] / c["x"][:, 0])
    px = 130.0 / W                                        # arcsec per pixel
    x = W / 2 + c["x"][:, 1] / c["x"][:, 0] * 206265 / px
    y = H / 2 - c["x"][:, 2] / c["x"][:, 0] * 206265 / px
    da = co.angular_distance(c["z"]) * 1e3
    s = r["re"] / da * 206265 / px
    img = np.zeros((H, W, 3))
    f3 = np.stack([f[:, 3], f[:, 2], 0.5 * (f[:, 0] + f[:, 1])], 1)
    # smooth body, then its clumps: the very ones a close view would show
    share = 0.10 + 0.55 * r["clumpy"]
    big = s > 2.2
    q = np.sqrt(r["thick"] ** 2 + (1 - r["thick"] ** 2) * r["face"] ** 2)
    wv._stamps(img, x, y, f3 * np.where(big, 1 - share, 1)[:, None], np.maximum(s, 0.45), q, r["roll"])
    for i in np.flatnonzero(big):
        g = dict(id=r["id"][i], t=float(co.age(c["z"][i])), re=r["re"][i], vrot=r["vrot"][i], clumpy=r["clumpy"][i], thick=r["thick"][i], quiet=r["quiet"][i])
        k = gv.clumps(g)
        ca, sa = np.cos(r["roll"][i]), np.sin(r["roll"][i])
        u, v = k[:, 0] / r["re"][i] * s[i], k[:, 1] / r["re"][i] * s[i] * q[i]
        blue = f3[i] * np.array([0.7, 1.0, 1.35])
        w = k[:, 4:5] / k[:, 4].sum() * share[i] * blue
        wv._stamps(img, x[i] + u * ca - v * sa, y[i] + u * sa + v * ca, w, np.maximum(k[:, 3] / r["re"][i] * s[i], 0.5), np.ones(len(k)), np.zeros(len(k)))
    # the telescope: 0.07 to 0.15 arcsec blur by band, sky noise of a long exposure
    from scipy.ndimage import gaussian_filter
    for b, w in enumerate((0.145, 0.075, 0.05)):
        img[..., b] = gaussian_filter(img[..., b], w / 2.355 / px)
    rng = np.random.default_rng(2)
    noise = np.array([0.16, 0.11, 0.11]) * px / 0.08
    lin = img + rng.normal(size=img.shape) * noise
    # equal weights in f_nu, as such composites are made
    u, _ = film.develop(np.maximum(lin * np.array([0.8, 1.0, 1.25]) + 0.02, 0), exposure=0.30, share=0.02, sat=1.45)
    n = int((f[:, 2] > 5).sum())
    u = film.label(u, ["The same universe as an infrared deep field", f"130 x 73 arcsec along +x; red 4.4, green 2.0, blue 0.9-1.15 micron; {n} galaxies above 5 nJy at 2 micron",
                       f"most distant drawn: z = {c['z'].max():.1f}"], bar=(int(10 / px), "10 arcsec"))
    film.save(f"{OUT}/deep_field.png", u, lin)
    print(len(x), "objects", n, flush=True)


def _eye():
    """The same galaxies as seen from here: by eye, and by a camera whose bands
    move with redshift. Dimming with distance is taken out in both rows."""
    import galaxy_view as gv
    zs = (0.2, 0.8, 1.6, 3.0, 5.0, 8.0)
    w, h = W // 4, W // 4
    top, bot = [], []
    for z in zs:
        Mh = 10 ** np.interp(z, [0, 2, 8], [12.0, 11.9, 11.1])
        i, r = find(z, Mh, lambda r: np.log10(r["sfr"]) - 3 * r["quiet"] - abs(np.log10(r["auv"] / 0.8)))
        a = {}
        for sh in (0.0, z):
            g = gv.pick(r, i)
            g["shift"] = sh
            a[sh], _, s = gv.render(g, w, h, incl=40, ss=1 if STEP < 1 else 2, steps=int(110 * STEP))
        u0, ex = film.develop(a[0.0], key=0.75, pct=98.5)
        # the eye keeps the exposure of the shifting camera: same surface light
        u1, _ = film.develop(a[z], exposure=ex)
        bot.append(film.label(u0, [f"z = {z:g}, camera shifted"], size=17, at=(14, 12)))
        top.append(film.label(u1, [f"z = {z:g}, by eye", "" if z < 6 else "no light left in the visible"], size=20, at=(14, 12)))
    film.save(f"{OUT}/eye_and_camera.png", np.vstack([np.hstack(top), np.hstack(bot)]))


SCENES = {
    "first": _first_wide, "firstnear": _first_near, "firstbang": lambda: _first_near(True), "bubble": _bubble, "quasar": _quasar, "ages": _ages, "deep": _deep, "eye": _eye,
    "web0": lambda: _web(0, 10), "web1": lambda: _web(1, 10), "web3": lambda: _web(3, 10), "web6": lambda: _web(6, 10, 2.0), "web12": lambda: _web(12, 10, 3.0),
    "clumpy": lambda: _close("clumpy_disc", 2.2, 3e11, lambda r: r["clumpy"] - 3 * abs(r["settled"] - 0.6) + 0.9 * np.log10(r["sfr"]) - 2 * abs(np.log10(r["re"] / 3.2)), "Clumpy, gas-rich disc", incl=42, key=0.8),
    "edge": lambda: _close("thick_disc", 1.8, 2.2e11, lambda r: r["clumpy"] + 1.5 * np.log10(r["re"]) - 2 * r["quiet"], "Thick clumpy disc from the side", incl=86, az=50, key=0.9),
    "dusty": lambda: _close("dusty_giant", 2.6, 6e12, lambda r: np.log10(r["sfr"]) + 0.5 * np.log10(r["mu"]) - 4 * r["quiet"], "Dusty giant", incl=60),
    "burst": lambda: _close("compact_starburst", 7, 2.5e11, lambda r: np.log10(r["sfr"]) - 3 * np.log10(r["re"]), "Compact starburst", incl=50, key=0.8, pct=99.0, wide=19),
    "dwarf": lambda: _close("blue_dwarf", 5, 3e10, lambda r: np.log10(r["sfr"] / r["Ms"]) - abs(np.log10(r["re"] / 0.8)) * 2, "Faint blue dwarf", incl=60),
}

if __name__ == "__main__":
    OUT = sys.argv[1]
    for n in sys.argv[2:]:
        t = time.time()
        SCENES[n]()
        print(n, f"{time.time() - t:.0f} s", flush=True)
