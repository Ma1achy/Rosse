"""Close view of one galaxy: a march through stars, glowing gas and dust.

Input is one row of `galaxies.record`; nothing is set by hand except the
camera. Old stars, young stars, nebulae and dust are separate densities, each
normalised to the record's total, so the light on the picture is the light of
the galaxy. Clumps live on orbits and have birth and fade times, so any moment
can be drawn.

APPROXIMATE: dust scattering is one bounce of the smooth field; turbulence is
lognormal noise with an energy slope, not a flow; young light in clumps is
treated as a soft ball plus star clusters as points.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import cosmology as co
import film
import galaxies as ga
import light
from noise import fbm, ridge, perlin

RGB_LAM = np.array([0.612, 0.550, 0.455])
KRGB = np.interp(RGB_LAM, light.WAVE, light.K_EXT)


def pick(rec, i):
    return {k: (v[i] if isinstance(v, np.ndarray) and v.ndim else v) for k, v in rec.items()}


def clumps(g):
    """Giant star-forming clumps alive now: place, size, share of young light."""
    t = g["t"]
    Rd = g["re"] / 1.68
    n = 26
    ids = np.full(n, g["id"], np.uint64) + np.arange(n, dtype=np.uint64) * np.uint64(1000003)
    life = 0.12 + 0.35 * ga.hash01(ids, 60)                        # Gyr
    ph = t / life + ga.hash01(ids, 61)
    turn = np.floor(ph)
    age = (ph - turn) * life
    ids2 = ids ^ (turn.astype(np.int64).astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15))
    R = Rd * (0.35 + 2.6 * ga.hash01(ids2, 62) ** 0.8) * (1 - 0.35 * (age / life))      # sinks inward
    om = g["vrot"] / np.sqrt(R * R + (0.4 * Rd) ** 2) * 1.0227      # rad/Gyr
    phi = 2 * np.pi * ga.hash01(ids2, 63) + om * age
    m = ga.hash01(ids2, 64) ** -0.75                                # number falls as 1/m^2
    m = np.minimum(m, 12) * np.sin(np.pi * np.clip(age / life, 0, 1)) ** 0.7
    # thick, unsettled discs hold big clumps, settled ones only small knots
    share = 0.07 + 0.42 * g["clumpy"]
    w = share * m / m.sum()
    size = Rd * (0.09 + 0.12 * g["clumpy"]) * (m / m.max()) ** 0.33 * (0.8 + 0.5 * ga.hash01(ids2, 65))
    z = g["thick"] * Rd * 0.5 * ga.normal(ids2, 66)
    return np.stack([R * np.cos(phi), R * np.sin(phi), z, size, w, age / life], 1)


@njit(fastmath=True)
def _fields(x, y, z, p, c, octv, seed, out):
    """out: old stars, young stars, nebula, gas (relative densities)."""
    Rd, th, settled, arms, pitch, bar, bulge, rb, qb, clumpy, sg, twist, bury = p[:13]
    # unsettled discs are bent and lopsided
    a = 0.55 * (1 - settled) * Rd
    if a > 0.02 * Rd:
        k = 0.45 / Rd
        wx = perlin(x * k + 3.1, y * k, z * k, seed + 50) * a * 2
        wy = perlin(x * k, y * k + 9.2, z * k, seed + 51) * a * 2
        wz = perlin(x * k, y * k, 5.5, seed + 52) * a * 1.1
        x, y, z = x + wx, y + wy, z + wz
    R2 = x * x + y * y
    R = np.sqrt(R2) + 1e-9
    h = th * Rd * (0.75 + 0.25 * R / Rd)
    arm = 1.0
    armg = 1.0
    if arms > 0:
        ph = np.arctan2(y, x)
        w = fbm(x * 0.55 / Rd, y * 0.55 / Rd, 2.2, seed + 60, 2.0, 0.6) * 0.5
        s = np.cos(arms * (ph - np.log(R / Rd + 0.12) / pitch - twist) + w * 1.6)
        amp = min(1.0, R / (0.7 * Rd)) * np.exp(-((R / (4.2 * Rd)) ** 4))
        s = s + 0.25 * s * abs(s)
        arm = 1 + 0.30 * amp * s
        armg = np.exp(1.9 * amp * (1 - 0.8 * bury) * (s - 0.6))
    disc = np.exp(-np.sqrt(R2 + 0.01 * Rd * Rd) / Rd)
    if R > 3.6 * Rd:                       # discs end: a break, not a haze
        disc *= np.exp(-0.55 * (R / Rd - 3.6) - 0.3 * (R / Rd - 3.6) ** 2)
    v = np.cosh(min(abs(z) / h, 20.0)) ** -2 / h
    old = (1 - bulge) * disc * v * arm / (4 * np.pi * Rd * Rd)
    if bar > 0:
        L = 1.1 * Rd
        xb = x * np.cos(twist) + y * np.sin(twist)
        yb = -x * np.sin(twist) + y * np.cos(twist)
        e = (xb / L) ** 2 + (yb / (0.32 * L)) ** 2 + (z / (0.28 * L)) ** 2
        old += bar * (1 - bulge) * 0.7 * np.exp(-1.6 * e) / (0.32 * 0.28 * L**3 * 2.75)
    rs = np.sqrt(R2 + (z / qb) ** 2)
    old += bulge * rb / (2 * np.pi * qb) / (rs + 0.03 * rb) / (rs + rb) ** 3
    out[0] = old
    # gas: a thinner, wider layer with a lognormal of turbulence
    hg = h * (0.35 + 0.45 * (1 - settled) + 1.7 * bury)          # deep columns bury the stars
    vg = np.exp(-0.5 * (z / hg) ** 2) / hg
    if vg * hg < 1e-4:
        out[1] = out[2] = out[3] = out[4] = 0.0
        return
    k = 1.0 / (0.42 * Rd * (0.5 + 0.8 * clumpy))
    # shear winds the texture of rotating discs into feathers
    sh = settled * 1.1 * np.log(R / Rd + 0.3)
    xs, ys = x * np.cos(sh) - y * np.sin(sh), x * np.sin(sh) + y * np.cos(sh)
    q1 = perlin(xs * k * 0.7, ys * k * 0.7, z * k, seed + 1)
    q2 = perlin(xs * k * 0.7 + 5.2, ys * k * 0.7 + 1.3, z * k, seed + 2)
    n = fbm((xs + q1 * 0.8 / k) * k, (ys + q2 * 0.8 / k) * k, z * k * 1.4, seed + 3, octv, 0.62)
    r = ridge((xs + q2 * 0.6 / k) * k * 1.3, (ys + q1 * 0.6 / k) * k * 1.3, z * k * 1.8, seed + 20, max(octv - 0.5, 1.0), 0.62)
    dg = np.exp(-R / (1.5 * Rd)) * vg * (1 - 0.8 * np.exp(-((R / (0.45 * Rd)) ** 2)) * (settled if bulge > 0.1 else 0.0))
    if R > 3.2 * Rd:
        dg *= np.exp(-0.8 * (R / Rd - 3.2) ** 2)
    if settled < 0.75:
        cav = perlin(xs * k * 0.55 + 11.0, ys * k * 0.55, z * k * 0.55, seed + 77)
        dg *= 1 - (1 - settled / 0.75) * 0.97 / (1 + np.exp(-(cav - 0.02) * 16))
    gas = dg * np.exp(sg * n - 0.5 * sg * sg) * (0.35 + 0.5 * bury + 2.6 * r * r) * armg
    young = dg * np.exp(1.4 * (sg * n - 0.7 * sg * sg)) * armg**1.4 * (0.25 + 2.2 * r) * np.exp(-R / (3 * Rd))
    cl, ne, hole = 0.0, 0.0, 1.0
    for i in range(c.shape[0]):
        s = c[i, 3]
        # no clump is thicker than the layer it formed in
        fl = max(1.0, s / (1.3 * h * (1 - 0.75 * bury)))
        dx, dy, dz = x - c[i, 0], y - c[i, 1], (z - c[i, 2] * (1 - 0.85 * bury)) * fl
        d2 = (dx * dx + dy * dy + dz * dz) / (s * s)
        if d2 > 40:
            continue
        # ragged edge: threads reach out, bays cut in
        d2 *= np.exp(0.9 * (0.38 - r) + 0.22 * n)
        b = c[i, 4] * fl / (15.75 * s**3) * np.exp(-0.5 * d2) * (0.35 + 2.0 * r * r + 0.25 * np.exp(0.8 * n))
        cl += b
        d = np.sqrt(d2)
        ne += b * 0.6 + c[i, 4] / (30.0 * s**3) * np.exp(-((d - 1.6 - 0.7 * c[i, 5]) / 0.75) ** 2) * (0.05 + 3.5 * r * r)
        hole *= 1 - 0.8 * (1 - 0.85 * bury) * np.exp(-0.5 * d2 / 1.6)
        gas += (0.22 + 1.6 * bury * bury) * c[i, 4] / (30.0 * s**3) * np.exp(-((d - 2.0 - 0.7 * c[i, 5]) / 0.8) ** 2) * (0.1 + 3.0 * r * r)
    out[1] = young
    out[2] = ne
    out[3] = gas * hole
    out[4] = cl


@njit(parallel=True, fastmath=True)
def _norm(p, c, seed, n, box):
    """Volume integrals of the relative densities."""
    s = np.zeros((n, 5))
    for i in prange(n):
        o = np.zeros(5)
        for j in range(n):
            for k in range(n // 2):
                x = box * (2 * (i + 0.5) / n - 1)
                y = box * (2 * (j + 0.5) / n - 1)
                z = box * 0.45 * (2 * (k + 0.5) / (n // 2) - 1)
                _fields(x, y, z, p, c, 3.0, seed, o)
                for a in range(5):
                    s[i, a] += o[a]
    return np.array([s[:, a].sum() for a in range(5)]) * (2 * box) ** 2 * 0.9 * box / (n * n * (n // 2))


@njit(parallel=True, fastmath=True)
def _march(W, H, eye, right, up, fwd, tanh, p, c, seed, nrm, E, kap, steps, rmax, zmax, detail, J0, depth_pts, pt_xy):
    img = np.zeros((H, W, 3))
    trans = np.ones((H, W, 3))
    for py in prange(H):
        o = np.zeros(5)
        for px in range(W):
            u = (2 * (px + 0.5) / W - 1) * tanh * W / H
            v = (1 - 2 * (py + 0.5) / H) * tanh
            d = fwd + u * right + v * up
            d /= np.sqrt((d * d).sum())
            b = (eye * d).sum()
            q = b * b - (eye * eye).sum() + rmax * rmax
            if q <= 0:
                continue
            q = np.sqrt(q)
            t0, t1 = max(-b - q, 0.0), -b + q
            if abs(d[2]) > 1e-6:
                a0, a1 = (-zmax - eye[2]) / d[2], (zmax - eye[2]) / d[2]
                t0, t1 = max(t0, min(a0, a1)), min(t1, max(a0, a1))
            if t1 <= t0:
                continue
            L = t1 - t0
            jit = ((np.sin(px * 12.9898 + py * 78.233) * 43758.5453) % 1.0 + 1.0) % 1.0
            dt = L / steps
            T = np.ones(3)
            col = np.zeros(3)
            for i in range(steps):
                t = t0 + (i + jit) * dt
                x, y, z = eye[0] + t * d[0], eye[1] + t * d[1], eye[2] + t * d[2]
                foot = max(t * tanh * 2 / H, dt * 0.5)
                oc = min(max(np.log2(detail / foot) - 0.5, 1.5), 8.0)
                _fields(x, y, z, p, c, oc, seed, o)
                for a in range(3):
                    em = 0.0
                    for m in range(3):
                        em += o[m] / nrm[m] * E[m, a]
                    em += o[4] / nrm[4] * E[3, a]
                    ka = o[3] / nrm[3] * kap[a]
                    # light of the smooth disc scattered once by the dust
                    em += 0.45 * ka * J0[a] * np.exp(-np.sqrt(x * x + y * y) / p[0])
                    tr = np.exp(-ka * dt)
                    # exact for a uniform step: a thick one shows only its face
                    col[a] += T[a] * em * ((1 - tr) / ka if ka * dt > 1e-4 else dt)
                    T[a] *= tr
                if T[1] < 1e-3:
                    break
            for a in range(3):
                img[py, px, a] = col[a]
                trans[py, px, a] = T[a]
    return img, trans


@njit(parallel=True, fastmath=True)
def _point_tau(pts, eye, p, c, seed, nrm, k, zmax, rmax):
    tau = np.zeros(len(pts))
    for i in prange(len(pts)):
        o = np.zeros(5)
        d = eye - pts[i]
        L = np.sqrt((d * d).sum())
        d /= L
        L = min(L, 2 * rmax, zmax * 2 / max(abs(d[2]), 0.05))
        n = 70
        s = 0.0
        for j in range(n):
            f = (j + 0.5) / n
            t = L * f * f
            _fields(pts[i, 0] + d[0] * t, pts[i, 1] + d[1] * t, pts[i, 2] + d[2] * t, p, c, 5.0, seed, o)
            s += o[3] * 2 * f * L / n
        tau[i] = s / nrm[3] * k
    return tau


def camera(dist, incl, az, W, H, fov):
    i, a = np.radians(incl), np.radians(az)
    eye = dist * np.array([np.sin(i) * np.cos(a), np.sin(i) * np.sin(a), np.cos(i)])
    fwd = -eye / dist
    right = np.cross(fwd, [0, 0, 1.0]) if incl > 0.5 else np.array([-np.sin(a), np.cos(a), 0.0])
    right /= np.linalg.norm(right)
    return eye, right, np.cross(right, fwd), fwd, np.tan(np.radians(fov) / 2)


def setup(g):
    """Fields, normalisation and colours of one record."""
    seed = int(np.uint64(g["id"]) % np.uint64(1 << 28))
    Rd = g["re"] / 1.68
    c = clumps(g)
    h = lambda l: float(ga.hash01(np.array([g["id"]], np.uint64), l)[0])
    bulge = np.clip(0.04 + 0.28 * g["settled"] * np.clip(np.log10(g["Ms"]) - 9.6, 0, 1.2) + 0.75 * g["quiet"], 0, 0.9)
    arms = (2 if h(70) < 0.7 else 3) if g["arms"] else 0
    sg = 0.95 + 0.35 * g["clumpy"] + 0.75 * (1 - g["settled"])
    Mgas = g["mu"] * g["Ms"]
    # A_V per gas column: 1.9e21 H/cm2 per mag at solar metals, He included
    col = 1.36 * 1.6726e-24 * 1.9e21 / 1.989e33 * (3.0857e21) ** 2     # Msun/kpc2 per mag
    logz = float(light.metals(g["Ms"], g["z"]))
    # dust as strong as it is where that light was made
    krgb = np.interp(RGB_LAM / (1 + float(g.get('shift', 0.0))), light.WAVE, light.K_EXT) / KRGB[1]
    kap = 0.4 * np.log(10) * Mgas / col * 10**logz * krgb
    av0 = 0.4 * np.log(10) * Mgas / col * 10**logz / (4 * np.pi * Rd * Rd)
    # a closed blanket of dust needs a settled disc; winds and fast turbulence
    # tear the gas of unsettled ones open
    bury = av0 / (av0 + 25) * g["settled"] ** 2
    p = np.array([Rd, g["thick"], g["settled"], arms, np.tan(np.radians(12 + 14 * h(71))), 0.5 * float(g["bar"]), bulge,
                  max(0.35 * Rd, 0.15), 0.55 + 0.4 * h(72), g["clumpy"], sg * (1 - 0.4 * bury), 2 * np.pi * h(73), bury], float)
    nrm = _norm(p, c, seed, 96, 5.5 * Rd)
    nrm = np.where(nrm > 1e-12, nrm, 1e30)
    # light: erg/s/Hz near 0.55 micron, as RGB
    lam = light.WAVE
    z = g["z"]
    old, yng, nuc = light.spectrum(g["Ms"], g["sfr"], z, 0.0, g["quiet"], g["lagn"], bool(g["red"]))
    stars = g["sfr"] * 1e7 * light.population(0.01, logz, None, neb=0.0)
    neb = yng - stars
    # stars of 10-100 Myr stay near the clumps, older ones spread
    mid = g["sfr"] * 0.9e8 * light.population(0.1, logz, None, young=-1e7, neb=0.0) * (100 / 90)
    old = np.maximum(old - mid, 0.05 * old)
    # birth clouds: young light is dimmed again where it is born (Charlot & Fall
    # 2000), by a share of the record's own dust column
    birth = 10 ** (-0.4 * 0.6 * g["auv"] / np.interp(0.15, lam, light.K_EXT) * light.K_EXT)
    stars, neb, mid = stars * birth, neb * birth, mid * np.sqrt(birth)
    share = float(c[:, 4].sum())
    sh = float(g.get("shift", 0.0))                              # seen from afar without a shifting camera
    rgb = lambda q: film.to_rgb(lam, q, sh)
    if sh > 0:
        import gas
        old, stars, neb, mid = (q * gas.transmission(lam * (1 + sh), sh) for q in (old, stars, neb, mid))
    E = np.stack([rgb(old), rgb(stars * 0.65 + mid) * (1 - share),
                  rgb(neb), rgb(stars * 0.65 + mid) * share])
    tau0 = kap / (4 * np.pi * Rd * Rd)
    J0 = E.sum(0) / (4 * np.pi * Rd * Rd) * 0.25 / (1 + 1.5 * tau0)
    return dict(p=p, c=c, seed=seed, nrm=nrm, E=E, kap=kap, J0=J0, Rd=Rd, stars=rgb(stars) * 0.35, nuc=rgb(nuc), g=g,
                gas=Mgas, logz=logz)


def clusters(s, n=900):
    """Young star clusters as points: numbers fall as 1/L^2."""
    g, c = s["g"], s["c"]
    ids = np.full(n, g["id"], np.uint64) * np.uint64(31) + np.arange(n, dtype=np.uint64) * np.uint64(7919)
    u = ga.hash01(ids, 80)
    share = c[:, 4].sum()
    cum = np.cumsum(c[:, 4])
    k = np.minimum(np.searchsorted(cum / share, u / np.minimum(share * 1.5, 0.9)), len(c) - 1)
    inn = u < np.minimum(share * 1.5, 0.9)
    off = np.stack([ga.normal(ids, 81 + a) for a in range(3)], 1)
    b = s["p"][12]
    flat = np.array([1, 1, 1 - 0.85 * b])                  # buried with their clump
    x = c[k, :3] * flat + off * c[k, 3:4] * 0.8 * flat
    R = s["Rd"] * -np.log(ga.hash01(ids, 85) * ga.hash01(ids, 86)) * 0.75
    ph = 2 * np.pi * ga.hash01(ids, 87)
    if s["p"][3] > 0:                                   # sit on the arms
        m = s["p"][3]
        ph = (np.floor(ga.hash01(ids, 88) * m) * 2 * np.pi / m + s["p"][11] + np.log(R / s["Rd"] + 0.12) / s["p"][4]
              + 0.35 * ga.normal(ids, 89) / np.sqrt(m))
    f = np.stack([R * np.cos(ph), R * np.sin(ph), 0.25 * s["p"][1] * s["Rd"] * ga.normal(ids, 90)], 1)
    L = np.minimum(ga.hash01(ids, 91) ** -0.95, n / 12)
    return np.where(inn[:, None], x, f), L / L.sum()


def render(g, W=1600, H=900, dist=None, incl=50, az=20, fov=26, steps=170, ss=1, width_kpc=None):
    """Returns linear RGB (relative surface brightness), transmission, scale."""
    s = setup(g)
    Rd = s["Rd"]
    width_kpc = width_kpc or 10.5 * Rd
    tanh = np.tan(np.radians(fov) / 2)
    dist = dist or width_kpc / 2 / (tanh * W / H)
    eye, right, up, fwd, tanh = camera(dist, incl, az, W, H, fov)
    rmax, zmax = 6.0 * Rd, max(min(6 * s["p"][1], 2.4), 2.5 * s["p"][6] + 0.6) * Rd
    img, tr = _march(W * ss, H * ss, eye, right, up, fwd, tanh, s["p"], s["c"], s["seed"], s["nrm"], s["E"], s["kap"], steps, rmax, zmax,
                     0.42 * Rd, s["J0"], 0, 0)
    if ss > 1:
        f = lambda a: a.reshape(H, ss, W, ss, 3).mean((1, 3))
        img, tr = f(img), f(tr)
    # points: flux over pixel area gives the same units as the march
    pts, L = clusters(s)
    allp = np.concatenate([pts, np.zeros((1, 3))])
    tau = _point_tau(allp, eye, s["p"], s["c"], s["seed"], s["nrm"], s["kap"][1], zmax, rmax)
    d = allp - eye
    zc = d @ fwd
    px = ((d @ right) / zc / (tanh * W / H) + 1) * W / 2 - 0.5
    py = (1 - (d @ up) / zc / tanh) * H / 2 - 0.5
    area = (2 * zc * tanh / H) ** 2
    ext = np.exp(-tau[:, None] * s["kap"] / s["kap"][1])
    light_ = np.concatenate([L[:, None] * s["stars"], s["nuc"][None]]) * ext / area[:, None]
    add_points(img, px, py, light_)
    return img, tr, dict(s, dist=dist, width=2 * dist * tanh * W / H, tau_nuc=float(tau[-1]))


def add_points(img, px, py, c):
    H, W = img.shape[:2]
    x, y = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = px - x, py - y
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        ok = (x + dx >= 0) & (x + dx < W) & (y + dy >= 0) & (y + dy < H)
        np.add.at(img, (y[ok] + dy, x[ok] + dx), c[ok] * w[ok, None])
